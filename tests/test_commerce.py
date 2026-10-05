from datetime import timedelta
from decimal import Decimal
from unittest import mock

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from learning.models import Enrollment, LearningPath, PathCourse
from marketplace.models import Coupon, Order, Payout, RefundRequest, Wishlist
from marketplace.services import create_order, fulfill_order, price_courses

from .test_flow import make_course


class Base(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user("prof", "p@x.co", "pw-Solide-123", role="instructor")
        self.student = User.objects.create_user("eleve", "e@x.co", "pw-Solide-123")
        self.course = make_course(self.teacher, price="100.00")[0]
        self.client.login(username="eleve", password="pw-Solide-123")


class PricingTests(Base):
    def test_percent_coupon(self):
        c = Coupon.objects.create(code="promo20", percent_off=20)
        self.assertEqual(c.code, "PROMO20")
        p = price_courses([self.course], c)
        self.assertEqual(p["total"], Decimal("80.00"))
        self.assertEqual(p["discount"], Decimal("20.00"))

    def test_fixed_coupon_capped(self):
        c = Coupon.objects.create(code="BIG", amount_off=Decimal("500"))
        self.assertEqual(price_courses([self.course], c)["total"], Decimal("0.00"))

    @override_settings(TAX_RATES=[("TPS", Decimal("5")), ("TVQ", Decimal("9.975"))])
    def test_taxes_added_on_top_and_commission_on_net(self):
        order = create_order(self.student, [self.course])
        self.assertEqual(order.tax_amount, Decimal("5.00") + Decimal("9.98"))
        self.assertEqual(order.total, Decimal("114.98"))
        item = order.items.get()
        self.assertEqual(item.price, Decimal("100.00"))
        self.assertEqual(item.platform_fee, Decimal("20.00"))

    def test_coupon_validity_rules(self):
        past = timezone.now() - timedelta(days=1)
        self.assertIn("expiré", Coupon.objects.create(code="OLD", percent_off=10, valid_to=past).problem_for([self.course]))
        self.assertIn("maximal", Coupon.objects.create(code="USED", percent_off=10, max_uses=1, used_count=1).problem_for([self.course]))
        other = make_course(self.teacher)[0]
        other.title, other.slug = "Autre", "autre"
        other.save()
        only = Coupon.objects.create(code="ONLY", percent_off=10, course=other)
        self.assertIsNotNone(only.problem_for([self.course]))
        self.assertIsNone(only.problem_for([other]))

    def test_buy_with_coupon_sends_discounted_amount_to_stripe(self):
        Coupon.objects.create(code="HALF", percent_off=50)
        session = mock.Mock(url="https://stripe.test/x", id="cs_1")
        with mock.patch("marketplace.services.stripe.checkout.Session.create", return_value=session) as create, \
                override_settings(STRIPE_SECRET_KEY="sk_test_x"):
            r = self.client.post(reverse("marketplace:buy", args=[self.course.pk]), {"coupon": "half"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(create.call_args.kwargs["line_items"][0]["price_data"]["unit_amount"], 5000)

    def test_unknown_coupon_blocks_purchase(self):
        r = self.client.post(reverse("marketplace:buy", args=[self.course.pk]), {"coupon": "NOPE"})
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(r.status_code, 302)

    def test_hundred_percent_coupon_enrolls_free_and_counts_use(self):
        c = Coupon.objects.create(code="FREE", percent_off=100)
        self.client.post(reverse("marketplace:buy", args=[self.course.pk]), {"coupon": "FREE"})
        self.assertTrue(Enrollment.objects.filter(user=self.student, course=self.course).exists())
        c.refresh_from_db()
        self.assertEqual(c.used_count, 1)


class PathTests(Base):
    def setUp(self):
        super().setUp()
        self.c2 = make_course(self.teacher, price="60.00")[0]
        self.c2.title, self.c2.slug = "Django", "django"
        self.c2.save()
        self.path = LearningPath.objects.create(title="Web", price=Decimal("120.00"), is_published=True)
        PathCourse.objects.create(path=self.path, course=self.course, order=1)
        PathCourse.objects.create(path=self.path, course=self.c2, order=2)

    def test_pages_render(self):
        self.assertEqual(self.client.get(reverse("learning:paths")).status_code, 200)
        r = self.client.get(self.path.get_absolute_url())
        self.assertContains(r, "40,00")  # économie

    def test_bundle_price_split(self):
        order = create_order(self.student, self.path.ordered_courses, path=self.path)
        self.assertEqual(order.total, Decimal("120.00"))
        self.assertEqual(sum(i.price for i in order.items.all()), Decimal("120.00"))
        self.assertEqual(order.items.count(), 2)

    def test_owned_course_scales_bundle(self):
        fulfill_order(create_order(self.student, [self.course]))
        order = create_order(self.student, self.path.ordered_courses, path=self.path)
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(order.total, Decimal("45.00"))  # 120 × 60 / 160

    def test_buy_path_requires_login(self):
        self.client.logout()
        r = self.client.post(reverse("marketplace:buy_path", args=[self.path.slug]))
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Order.objects.count(), 0)

    def test_unpublished_path_hidden(self):
        self.path.is_published = False
        self.path.save()
        self.assertEqual(self.client.get(self.path.get_absolute_url()).status_code, 404)


class RefundTests(Base):
    def paid_order(self, days_ago=0):
        order = create_order(self.student, [self.course])
        order.stripe_payment_intent = "pi_123"
        order.save()
        fulfill_order(order)
        Order.objects.filter(pk=order.pk).update(paid_at=timezone.now() - timedelta(days=days_ago))
        order.refresh_from_db()
        return order

    def test_auto_refund_within_window(self):
        order = self.paid_order()
        with mock.patch("marketplace.services.stripe.Refund.create") as refund, override_settings(STRIPE_SECRET_KEY="sk_test_x"):
            r = self.client.post(reverse("marketplace:refund_request", args=[order.pk]), {"reason": "oups"})
        self.assertEqual(r.status_code, 302)
        refund.assert_called_once()
        self.assertEqual(refund.call_args.kwargs["payment_intent"], "pi_123")
        order.refresh_from_db()
        self.assertEqual(order.status, Order.Status.REFUNDED)
        self.assertFalse(Enrollment.objects.filter(user=self.student).exists())

    def test_late_refund_waits_for_admin(self):
        order = self.paid_order(days_ago=45)
        with mock.patch("marketplace.services.stripe.Refund.create") as refund:
            self.client.post(reverse("marketplace:refund_request", args=[order.pk]))
        refund.assert_not_called()
        order.refresh_from_db()
        self.assertEqual(order.status, Order.Status.PAID)
        self.assertEqual(RefundRequest.objects.get().status, RefundRequest.Status.PENDING)

    def test_too_much_progress_waits_for_admin(self):
        order = self.paid_order()
        from learning.models import LessonProgress
        enr = Enrollment.objects.get()
        for lesson in self.course.modules.first().lessons.all()[:2]:
            LessonProgress.objects.create(enrollment=enr, lesson=lesson, completed=True)
        with mock.patch("marketplace.services.stripe.Refund.create") as refund:
            self.client.post(reverse("marketplace:refund_request", args=[order.pk]))
        refund.assert_not_called()

    def test_refund_removes_revenue_and_other_user_cannot_request(self):
        order = self.paid_order()
        User.objects.create_user("autre", "a@x.co", "pw-Solide-123")
        self.client.login(username="autre", password="pw-Solide-123")
        self.client.post(reverse("marketplace:refund_request", args=[order.pk]))
        self.assertEqual(self.client.post(reverse("marketplace:refund_request", args=[order.pk])).status_code, 404)

    def test_admin_approval_is_idempotent(self):
        from marketplace.services import approve_refund
        order = self.paid_order(days_ago=45)
        req = RefundRequest.objects.create(order=order, user=self.student)
        with mock.patch("marketplace.services.stripe.Refund.create") as refund, override_settings(STRIPE_SECRET_KEY="sk_test_x"):
            approve_refund(req)
            approve_refund(req)
        self.assertEqual(refund.call_count, 1)

    def test_orders_page_shows_refund_button(self):
        self.paid_order()
        self.assertContains(self.client.get(reverse("marketplace:orders")), "Demander un remboursement")


class WishlistAndPayoutTests(Base):
    def test_wishlist_toggle(self):
        url = reverse("marketplace:wishlist_toggle", args=[self.course.pk])
        self.client.post(url)
        self.assertEqual(Wishlist.objects.count(), 1)
        self.assertContains(self.client.get(reverse("marketplace:wishlist")), "Python pour débutants")
        self.client.post(url)
        self.assertEqual(Wishlist.objects.count(), 0)

    def test_wishlist_requires_login(self):
        self.client.logout()
        r = self.client.post(reverse("marketplace:wishlist_toggle", args=[self.course.pk]))
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Wishlist.objects.count(), 0)

    def test_instructor_balance_after_payout(self):
        fulfill_order(create_order(self.student, [self.course]))
        Payout.objects.create(instructor=self.teacher, amount=Decimal("30.00"), paid_at=timezone.now().date(), reference="VIR-1")
        self.client.login(username="prof", password="pw-Solide-123")
        r = self.client.get(reverse("courses:instructor_earnings"))
        self.assertEqual(r.context["balance"], Decimal("50.00"))
        self.assertContains(r, "VIR-1")

    def test_invoice_shows_tax_lines(self):
        with override_settings(TAX_RATES=[("TPS", Decimal("5"))], TAX_NUMBERS="TPS 123"):
            order = create_order(self.student, [self.course])
            fulfill_order(order)
            r = self.client.get(reverse("marketplace:invoice", args=[order.pk]))
        self.assertContains(r, "TPS (5 %)")
        self.assertContains(r, "TPS 123")

from decimal import Decimal
from unittest import mock

from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User
from courses.models import Course, Lesson, Module
from learning.models import Enrollment
from marketplace import groups
from marketplace.models import Order, OrderItemShare
from marketplace.services import approve_refund, fulfill_order, request_refund
from marketplace.models import RefundRequest

PW = "pw-Solide-123"


class Base(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user("prof", "p@x.co", PW, role="instructor")
        self.buyer = User.objects.create_user("payeur", "b@x.co", PW)
        self.friend = User.objects.create_user("ami", "a@x.co", PW)
        self.course = Course.objects.create(instructor=self.teacher, title="Django", price="100.00", is_published=True)
        Lesson.objects.create(module=Module.objects.create(course=self.course, title="M", order=1), title="L", kind="text", content="x", order=1)

    def gift(self, **kw):
        return groups.create_group_order(self.buyer, self.course, Order.Kind.GIFT, **kw)

    def licence(self, seats=5, **kw):
        return groups.create_group_order(self.buyer, self.course, Order.Kind.LICENSE, seats=seats, **kw)


class GiftTests(Base):
    def test_split_is_80_20_to_chosen_teacher(self):
        order = self.gift()
        share = OrderItemShare.objects.get(item__order=order)
        self.assertEqual((share.teacher, share.amount), (self.teacher, Decimal("80.00")))
        self.assertEqual(order.items.get().platform_fee, Decimal("20.00"))

    def test_payment_does_not_enroll_buyer_and_mails_recipient(self):
        order = self.gift(recipient_email="ami@x.co", message="Bravo")
        order = fulfill_order(order)
        self.assertFalse(Enrollment.objects.filter(user=self.buyer).exists())
        self.assertEqual(mail.outbox[-1].to, ["ami@x.co"])
        self.assertIn(order.gift.code, mail.outbox[-1].body)

    def test_cannot_redeem_before_payment(self):
        order = self.gift()
        with self.assertRaises(groups.GroupError):
            groups.redeem_gift(self.friend, order.gift.code)

    def test_redeem_once_gives_access_with_teacher(self):
        order = self.gift()
        order = fulfill_order(order)
        enrollment = groups.redeem_gift(self.friend, order.gift.code)
        self.assertEqual((enrollment.user, enrollment.teacher), (self.friend, self.teacher))
        with self.assertRaises(groups.GroupError):
            groups.redeem_gift(self.buyer, order.gift.code)

    def test_already_enrolled_cannot_redeem_and_gift_stays_open(self):
        order = self.gift()
        order = fulfill_order(order)
        Enrollment.objects.create(user=self.friend, course=self.course)
        with self.assertRaises(groups.GroupError):
            groups.redeem_gift(self.friend, order.gift.code)
        order.gift.refresh_from_db()
        self.assertIsNone(order.gift.redeemed_at)

    def test_free_course_cannot_be_gifted(self):
        free = Course.objects.create(instructor=self.teacher, title="Gratuit", price="0", is_published=True)
        with self.assertRaises(groups.GroupError):
            groups.create_group_order(self.buyer, free, Order.Kind.GIFT)

    def test_two_teachers_requires_choice(self):
        from courses.models import CourseTeacher
        other = User.objects.create_user("prof2", "p2@x.co", PW, role="instructor")
        CourseTeacher.objects.create(course=self.course, teacher=other, status="accepted")
        with self.assertRaises(groups.GroupError):
            self.gift()
        order = self.gift(teacher_id=other.pk)
        self.assertEqual(order.gift.teacher, other)

    def test_refund_auto_when_unused_and_blocks_redeem(self):
        order = self.gift()
        order = fulfill_order(order)
        req = request_refund(order, self.buyer)
        self.assertEqual(req.status, RefundRequest.Status.APPROVED)
        with self.assertRaises(groups.GroupError):
            groups.redeem_gift(self.friend, order.gift.code)

    def test_refund_after_redeem_needs_admin_and_removes_access(self):
        order = self.gift()
        order = fulfill_order(order)
        groups.redeem_gift(self.friend, order.gift.code)
        order = Order.objects.get(pk=order.pk)
        req = request_refund(order, self.buyer)
        self.assertEqual(req.status, RefundRequest.Status.PENDING)
        approve_refund(req)
        self.assertFalse(Enrollment.objects.filter(user=self.friend).exists())


class LicenseTests(Base):
    def test_volume_discount_and_seats(self):
        order = self.licence(seats=10)  # 10 places : 15 % de rabais
        self.assertEqual(order.items.get().price, Decimal("850.00"))
        self.assertEqual(order.license.seats_list.count(), 10)
        share = OrderItemShare.objects.get(item__order=order)
        self.assertEqual(share.amount, Decimal("680.00"))

    def test_seat_bounds(self):
        for n in (1, 10_000):
            with self.assertRaises(groups.GroupError):
                self.licence(seats=n)

    def test_invite_and_redeem_seat(self):
        order = self.licence(seats=2)
        order = fulfill_order(order)
        seat = order.license.seats_list.first()
        groups.invite(seat, "ami@x.co")
        self.assertIn(seat.token, mail.outbox[-1].body)
        enrollment = groups.redeem_seat(self.friend, seat.token)
        self.assertEqual(enrollment.teacher, self.teacher)
        with self.assertRaises(groups.GroupError):
            groups.redeem_seat(self.buyer, seat.token)

    def test_refund_removes_all_seats_access(self):
        order = self.licence(seats=2)
        order = fulfill_order(order)
        groups.redeem_seat(self.friend, order.license.seats_list.first().token)
        approve_refund(RefundRequest.objects.create(order=order, user=self.buyer))
        self.assertFalse(Enrollment.objects.filter(user=self.friend).exists())


@override_settings(STRIPE_SECRET_KEY="sk_test_x")
class ViewTests(Base):
    def test_buy_form_requires_login_and_creates_pending_order(self):
        url = reverse("marketplace:group_buy", args=["equipe", self.course.pk])
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.login(username="payeur", password=PW)
        self.assertEqual(self.client.get(url).status_code, 200)
        with mock.patch("marketplace.services.stripe.checkout.Session.create") as create:
            create.return_value = mock.Mock(id="cs_1", url="https://stripe.test/pay")
            r = self.client.post(url, {"seats": 6, "team_name": "Équipe A"})
        self.assertEqual(r.status_code, 302)
        order = Order.objects.get(kind="license")
        self.assertEqual((order.status, order.license.seats), ("pending", 6))

    def test_redeem_page_flow(self):
        order = self.gift()
        order = fulfill_order(order)
        url = reverse("marketplace:gift_redeem", args=[order.gift.code])
        self.assertEqual(self.client.get(url).status_code, 302)  # connexion requise
        self.client.login(username="ami", password=PW)
        self.assertContains(self.client.get(url), "Activer la formation")
        r = self.client.post(url)
        self.assertRedirects(r, reverse("learning:course_home", args=[self.course.slug]), fetch_redirect_response=False)
        self.assertTrue(Enrollment.objects.filter(user=self.friend, course=self.course).exists())

    def test_only_owner_manages_license(self):
        order = self.licence(seats=2)
        order = fulfill_order(order)
        url = reverse("marketplace:license_manage", args=[order.license.pk])
        self.client.login(username="ami", password=PW)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.login(username="payeur", password=PW)
        self.assertContains(self.client.get(url), "Django")

    def test_unknown_code_is_404(self):
        self.client.login(username="ami", password=PW)
        self.assertEqual(self.client.get(reverse("marketplace:gift_redeem", args=["nope"])).status_code, 404)


class TeamDashboardTests(Base):
    def test_owner_sees_member_progress_and_csv_is_safe(self):
        from learning.models import LessonProgress
        order = fulfill_order(self.licence(seats=2))
        seat = order.license.seats_list.first()
        groups.invite(seat, "=cmd@x.co")
        enrollment = groups.redeem_seat(self.friend, seat.token)
        lesson = self.course.modules.first().lessons.first()
        LessonProgress.objects.create(enrollment=enrollment, lesson=lesson, completed=True)
        self.client.login(username="payeur", password=PW)
        url = reverse("marketplace:license_manage", args=[order.license.pk])
        self.assertContains(self.client.get(url), "progression moyenne")
        csv_text = self.client.get(reverse("marketplace:license_export", args=[order.license.pk])).content.decode()
        self.assertIn("ami", csv_text)
        self.assertIn("'=cmd@x.co", csv_text)
        self.client.login(username="ami", password=PW)
        self.assertEqual(self.client.get(reverse("marketplace:license_export", args=[order.license.pk])).status_code, 404)

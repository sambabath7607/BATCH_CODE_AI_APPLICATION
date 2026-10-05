from decimal import Decimal
from types import SimpleNamespace
from unittest import mock

from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User
from courses.models import Course, Lesson, Module
from learning.models import Enrollment
from marketplace import installments
from marketplace.models import InstallmentPlan, Order, RefundRequest
from marketplace.services import approve_refund, confirm_session, create_checkout_session, create_order

PW = "pw-Solide-123"
KEY = override_settings(STRIPE_SECRET_KEY="sk_test_x", STRIPE_WEBHOOK_SECRET="whsec_x")


class Base(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user("prof", "p@x.co", PW, role="instructor")
        self.student = User.objects.create_user("eleve", "e@x.co", PW)
        self.course = Course.objects.create(instructor=self.teacher, title="Django", price="100.00", is_published=True)
        Lesson.objects.create(module=Module.objects.create(course=self.course, title="M", order=1), title="L", kind="text", content="x", order=1)

    def plan_order(self, n=3):
        return create_order(self.student, [self.course], installments=n)

    def invoice_event(self, order, inv="in_1", kind="invoice.paid", amount=3333):
        plan = order.installment_plan
        return {"type": kind, "data": {"object": {
            "id": inv, "subscription": plan.stripe_subscription_id or "sub_1", "payment_intent": f"pi_{inv}",
            "amount_paid": amount, "subscription_details": {"metadata": {"order_id": str(order.pk)}},
        }}}


class SplitTests(TestCase):
    def test_split_never_loses_cents(self):
        base, rest = installments.split_installments(Decimal("100.00"), 3)
        self.assertEqual((base, rest), (3333, 1))
        self.assertEqual(base * 3 + rest, 10000)

    def test_rules(self):
        self.assertTrue(installments.installment_allowed(Decimal("100"), 3))
        self.assertFalse(installments.installment_allowed(Decimal("40"), 3))  # sous le minimum
        self.assertFalse(installments.installment_allowed(Decimal("100"), 12))  # nombre non proposé


@KEY
class PlanTests(Base):
    def test_create_requires_allowed_option(self):
        with self.assertRaises(ValueError):
            create_order(self.student, [self.course], installments=12)

    def test_checkout_is_subscription_with_monthly_price_and_remainder(self):
        order = self.plan_order()
        with mock.patch("marketplace.services.stripe.checkout.Session.create", return_value=SimpleNamespace(id="cs_1", url="u")) as c:
            create_checkout_session(order)
        kw = c.call_args.kwargs
        self.assertEqual(kw["mode"], "subscription")
        main, extra = kw["line_items"]
        self.assertEqual(main["price_data"]["unit_amount"], 3333)
        self.assertEqual(main["price_data"]["recurring"], {"interval": "month"})
        self.assertEqual(extra["price_data"]["unit_amount"], 1)
        self.assertEqual(kw["subscription_data"]["metadata"]["order_id"], str(order.pk))

    def test_first_invoice_grants_access_and_is_counted_once(self):
        order = self.plan_order()
        for _ in range(2):  # rejeu du même événement
            installments.handle_event(self.invoice_event(order))
        order.refresh_from_db()
        self.assertEqual(order.status, "paid")
        plan = order.installment_plan
        plan.refresh_from_db()
        self.assertEqual((plan.paid_count, plan.status), (1, "active"))
        self.assertTrue(Enrollment.objects.filter(user=self.student, course=self.course).exists())

    def test_subscription_stops_after_last_payment(self):
        order = self.plan_order()
        with mock.patch("marketplace.installments.stripe.Subscription.cancel") as cancel:
            for i in range(3):
                installments.handle_event(self.invoice_event(order, inv=f"in_{i}"))
        plan = InstallmentPlan.objects.get()
        self.assertEqual((plan.paid_count, plan.status), (3, "completed"))
        cancel.assert_called_once_with("sub_1")

    def test_default_revokes_access_but_keeps_payments(self):
        order = self.plan_order()
        installments.handle_event(self.invoice_event(order))
        plan = InstallmentPlan.objects.get()
        event = {"type": "customer.subscription.deleted", "data": {"object": {"id": plan.stripe_subscription_id, "metadata": {"order_id": str(order.pk)}}}}
        installments.handle_event(event)
        plan.refresh_from_db()
        self.assertEqual(plan.status, "defaulted")
        self.assertFalse(Enrollment.objects.exists())
        self.assertEqual(plan.payments.count(), 1)

    def test_unrelated_events_ignored(self):
        self.assertFalse(installments.handle_event({"type": "invoice.paid", "data": {"object": {"id": "x", "subscription": "sub_none"}}}))

    def test_failed_payment_notifies_student(self):
        from notifications.models import Notification
        order = self.plan_order()
        installments.handle_event(self.invoice_event(order))
        installments.handle_event(self.invoice_event(order, inv="in_2", kind="invoice.payment_failed"))
        self.assertTrue(Notification.objects.filter(user=self.student, title__contains="refusée").exists())

    def test_teacher_gets_only_paid_fraction(self):
        from marketplace.connect import releasable_fraction
        order = self.plan_order()
        installments.handle_event(self.invoice_event(order))
        order.refresh_from_db()
        self.assertEqual(releasable_fraction(order), Decimal("1") / Decimal("3"))

    def test_confirm_session_records_first_payment_without_webhook(self):
        order = self.plan_order()
        order.stripe_session_id = "cs_1"
        order.save()
        session = {"payment_status": "paid", "subscription": "sub_9", "payment_intent": None,
                   "invoice": {"id": "in_a", "payment_intent": "pi_a", "amount_paid": 3334}}
        class S(dict):
            payment_status = "paid"
        with mock.patch("marketplace.services.stripe.checkout.Session.retrieve", return_value=S(session)):
            confirm_session(order)
        plan = InstallmentPlan.objects.get()
        self.assertEqual((plan.paid_count, plan.stripe_subscription_id), (1, "sub_9"))
        self.assertTrue(Enrollment.objects.exists())

    def test_refund_cancels_subscription_and_refunds_every_payment(self):
        order = self.plan_order()
        installments.handle_event(self.invoice_event(order, inv="in_1"))
        installments.handle_event(self.invoice_event(order, inv="in_2"))
        order.refresh_from_db()
        req = RefundRequest.objects.create(order=order, user=self.student)
        with mock.patch("marketplace.installments.stripe.Subscription.cancel") as cancel, \
                mock.patch("marketplace.installments.stripe.Refund.create") as refund:
            approve_refund(req)
        cancel.assert_called_once()
        self.assertEqual(refund.call_count, 2)
        self.assertEqual(InstallmentPlan.objects.get().status, "cancelled")
        self.assertEqual(Order.objects.get().status, "refunded")

    def test_buy_view_with_installments_and_page_offers_them(self):
        self.client.login(username="eleve", password=PW)
        self.assertContains(self.client.get(self.course.get_absolute_url()), "3 mensualités")
        with mock.patch("marketplace.services.stripe.checkout.Session.create", return_value=SimpleNamespace(id="cs_1", url="https://s.test")) as c:
            self.client.post(reverse("marketplace:buy", args=[self.course.pk]), {"installments": "3"})
        self.assertEqual(c.call_args.kwargs["mode"], "subscription")
        self.assertEqual(InstallmentPlan.objects.get().total_count, 3)

    def test_cheap_course_has_no_installments(self):
        self.course.price = Decimal("30.00")
        self.course.save()
        self.client.login(username="eleve", password=PW)
        self.assertNotContains(self.client.get(self.course.get_absolute_url()), "mensualités")

    def test_webhook_routes_invoice_events(self):
        order = self.plan_order()
        with mock.patch("marketplace.views.construct_webhook_event", return_value=self.invoice_event(order)):
            r = self.client.post(reverse("marketplace:stripe_webhook"), b"{}", content_type="application/json", HTTP_STRIPE_SIGNATURE="x")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(InstallmentPlan.objects.get().paid_count, 1)

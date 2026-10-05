from datetime import timedelta
from decimal import Decimal
from types import SimpleNamespace
from unittest import mock

import stripe
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from courses.models import Course, Module, Lesson
from marketplace import connect
from marketplace.models import Order, OrderItemShare, RefundRequest, ShareTransfer
from marketplace.services import approve_refund, create_order, fulfill_order

PW = "pw-Solide-123"
KEY = override_settings(STRIPE_SECRET_KEY="sk_test_x")


class Base(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user("prof", "p@x.co", PW, role="instructor")
        self.student = User.objects.create_user("eleve", "e@x.co", PW)
        self.course = Course.objects.create(instructor=self.teacher, title="Python", price="100.00", is_published=True)
        Lesson.objects.create(module=Module.objects.create(course=self.course, title="M", order=1), title="L", kind="text", content="x", order=1)

    def sale(self, days_ago=40):
        order = create_order(self.student, [self.course])
        order.stripe_payment_intent = "pi_1"
        order.save()
        fulfill_order(order)
        Order.objects.filter(pk=order.pk).update(paid_at=timezone.now() - timedelta(days=days_ago))
        return Order.objects.get(pk=order.pk)


@KEY
class OnboardingTests(Base):
    def test_start_creates_express_account_once_and_redirects(self):
        self.client.login(username="prof", password=PW)
        with mock.patch("marketplace.connect.stripe.Account.create", return_value=SimpleNamespace(id="acct_1")) as acc, \
                mock.patch("marketplace.connect.stripe.AccountLink.create", return_value=SimpleNamespace(url="https://connect.stripe.test/x")):
            r = self.client.post(reverse("marketplace:connect_start"), {"country": "CA"})
            self.client.post(reverse("marketplace:connect_start"), {"country": "CA"})
        self.assertEqual(r["Location"], "https://connect.stripe.test/x")
        self.assertEqual(acc.call_count, 1)
        self.assertEqual(acc.call_args.kwargs["type"], "express")
        self.teacher.refresh_from_db()
        self.assertEqual(self.teacher.stripe_account_id, "acct_1")

    def test_country_must_be_allowed(self):
        self.client.login(username="prof", password=PW)
        with mock.patch("marketplace.connect.stripe.Account.create") as acc:
            self.client.post(reverse("marketplace:connect_start"), {"country": "ZZ"})
        acc.assert_not_called()

    def test_return_activates_only_when_stripe_says_so(self):
        self.teacher.stripe_account_id = "acct_1"
        self.teacher.save()
        self.client.login(username="prof", password=PW)
        pending = {"details_submitted": True, "payouts_enabled": False, "capabilities": {"transfers": "inactive"}}
        with mock.patch("marketplace.connect.stripe.Account.retrieve", return_value=pending):
            self.client.get(reverse("marketplace:connect_return"))
        self.teacher.refresh_from_db()
        self.assertFalse(self.teacher.stripe_payouts_enabled)
        ok = {"details_submitted": True, "payouts_enabled": True, "capabilities": {"transfers": "active"}}
        with mock.patch("marketplace.connect.stripe.Account.retrieve", return_value=ok):
            self.client.get(reverse("marketplace:connect_return"))
        self.teacher.refresh_from_db()
        self.assertTrue(self.teacher.stripe_payouts_enabled)

    def test_pages_need_instructor(self):
        self.client.login(username="eleve", password=PW)
        self.assertEqual(self.client.get(reverse("marketplace:payouts")).status_code, 403)
        self.client.login(username="prof", password=PW)
        self.assertEqual(self.client.get(reverse("marketplace:payouts")).status_code, 200)


@KEY
class TransferTests(Base):
    def enable(self):
        self.teacher.stripe_account_id, self.teacher.stripe_payouts_enabled = "acct_1", True
        self.teacher.save()

    def run_payouts(self):
        with mock.patch("marketplace.connect.stripe.Transfer.create", return_value=SimpleNamespace(id="tr_1")) as t:
            result = connect.pay_instructors()
        return result, t

    def test_transfer_after_hold_with_right_amount_and_idempotent(self):
        self.enable()
        self.sale()
        (count, total), t = self.run_payouts()
        self.assertEqual((count, total), (1, Decimal("80.00")))
        kwargs = t.call_args.kwargs
        self.assertEqual((kwargs["amount"], kwargs["destination"]), (8000, "acct_1"))
        share = OrderItemShare.objects.get()
        self.assertEqual(share.transferred, Decimal("80.00"))
        (count, _), t2 = self.run_payouts()
        self.assertEqual(count, 0)
        t2.assert_not_called()

    def test_no_transfer_during_hold_period(self):
        self.enable()
        self.sale(days_ago=3)
        (count, _), t = self.run_payouts()
        self.assertEqual(count, 0)
        t.assert_not_called()

    def test_no_transfer_without_active_account(self):
        self.sale()
        (count, _), t = self.run_payouts()
        self.assertEqual(count, 0)

    def test_pending_refund_blocks_transfer(self):
        self.enable()
        order = self.sale()
        RefundRequest.objects.create(order=order, user=self.student)
        (count, _), _ = self.run_payouts()
        self.assertEqual(count, 0)

    def test_refunded_order_never_transferred(self):
        self.enable()
        order = self.sale()
        Order.objects.filter(pk=order.pk).update(status="refunded")
        (count, _), _ = self.run_payouts()
        self.assertEqual(count, 0)

    def test_stripe_error_leaves_share_untouched_for_retry(self):
        self.enable()
        self.sale()
        with mock.patch("marketplace.connect.stripe.Transfer.create", side_effect=stripe.APIConnectionError("down")):
            count, _ = connect.pay_instructors()
        self.assertEqual(count, 0)
        self.assertEqual(OrderItemShare.objects.get().transferred, Decimal("0.00"))
        self.assertEqual(self.run_payouts()[0][0], 1)

    def test_dry_run_sends_nothing(self):
        self.enable()
        self.sale()
        with mock.patch("marketplace.connect.stripe.Transfer.create") as t:
            count, total = connect.pay_instructors(dry_run=True)
        self.assertEqual((count, total), (1, Decimal("80.00")))
        t.assert_not_called()

    def test_refund_after_transfer_reverses_it(self):
        self.enable()
        order = self.sale(days_ago=40)
        self.run_payouts()
        req = RefundRequest.objects.create(order=order, user=self.student)
        with mock.patch("marketplace.services.stripe.Refund.create"), \
                mock.patch("marketplace.connect.stripe.Transfer.create_reversal") as rev:
            approve_refund(req)
        rev.assert_called_once()
        self.assertTrue(ShareTransfer.objects.get().reversed)
        self.assertEqual(OrderItemShare.objects.get().transferred, Decimal("0.00"))

    def test_failed_reversal_alerts_admin(self):
        from notifications.models import Notification
        admin = User.objects.create_user("adm", "a@x.co", PW, role="admin")
        self.enable()
        order = self.sale()
        self.run_payouts()
        req = RefundRequest.objects.create(order=order, user=self.student)
        with mock.patch("marketplace.services.stripe.Refund.create"), \
                mock.patch("marketplace.connect.stripe.Transfer.create_reversal", side_effect=stripe.APIConnectionError("x")):
            approve_refund(req)
        self.assertTrue(Notification.objects.filter(user=admin, title__contains="Reprise").exists())

    def test_command_runs(self):
        from django.core.management import call_command
        from io import StringIO
        out = StringIO()
        call_command("pay_instructors", "--dry-run", stdout=out)
        self.assertIn("0 virement", out.getvalue())

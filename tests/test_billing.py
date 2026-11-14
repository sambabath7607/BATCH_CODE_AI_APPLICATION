"""Commerce : commandes, paiement unique, abonnements, renouvellement, annulation, remboursement, factures,
registre des paiements (webhooks Stripe), Academy tout inclus, forfaits et devis. Stripe est simulé."""
import time
from decimal import Decimal
from types import SimpleNamespace
from unittest import mock

from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User
from accounts.roles import has_role
from billing import ledger, services
from billing.access import has_academy_access, open_course
from billing.models import Invoice, Order, Payment, Subscription, SubscriptionPlan
from billing.webhooks import handle_event
from courses.models import Course
from learning.models import Enrollment
from solutions.models import QuoteRequest, ServicePackage

STRIPE = override_settings(STRIPE_SECRET_KEY="sk_test_fake", STRIPE_WEBHOOK_SECRET="whsec_fake", SALES_EMAIL="ventes@x.co")


def event(etype, obj, eid="evt_1"):
    return {"id": eid, "type": etype, "data": {"object": obj}}


def stripe_sub(user, plan, status="active", sub_id="sub_1", cancel=False):
    return {"id": sub_id, "status": status, "cancel_at_period_end": cancel, "customer": "cus_1",
            "current_period_end": int(time.time()) + 30 * 86400,
            "metadata": {"kind": "billing_subscription", "user_id": str(user.pk), "plan_id": str(plan.pk), "division": plan.division}}


@STRIPE
class OrderTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("client", "client@x.co", "pw-Solide-123")
        self.package = ServicePackage.objects.create(division="software", name="Site vitrine", summary="Un site", price=Decimal("1500"),
                                                     deposit_percent=30)

    def test_create_order_totals(self):
        order = services.create_order(self.user, [(self.package, "Acompte", Decimal("450"), 1), (None, "Option", Decimal("50"), 2)])
        self.assertEqual(order.subtotal, Decimal("550.00"))
        self.assertEqual(order.total, Decimal("550.00"))
        self.assertEqual(order.items.first().item, self.package)

    @override_settings(TAX_RATES=[("TPS", Decimal("5"))])
    def test_taxes_added(self):
        order = services.create_order(self.user, [(None, "Service", Decimal("100"), 1)])
        self.assertEqual(order.tax_amount, Decimal("5.00"))
        self.assertEqual(order.total, Decimal("105.00"))

    def test_invalid_lines_refused(self):
        with self.assertRaises(ValueError):
            services.create_order(self.user, [])
        with self.assertRaises(ValueError):
            services.create_order(self.user, [(None, "X", Decimal("-1"), 1)])

    def test_deposit_amount(self):
        self.assertEqual(self.package.deposit_amount, Decimal("450.00"))
        self.assertTrue(self.package.can_book_online)

    @mock.patch("billing.services.stripe.checkout.Session.create")
    def test_book_package_starts_checkout(self, create):
        create.return_value = SimpleNamespace(id="cs_1", url="https://checkout.stripe.test/cs_1")
        self.client.force_login(self.user)
        r = self.client.post(reverse("solutions:book", args=[self.package.slug]))
        self.assertRedirects(r, "https://checkout.stripe.test/cs_1", fetch_redirect_response=False)
        order = Order.objects.get()
        self.assertEqual(order.kind, Order.Kind.DEPOSIT)
        self.assertEqual(order.total, Decimal("450.00"))
        self.assertEqual(order.stripe_session_id, "cs_1")
        self.assertEqual(create.call_args.kwargs["metadata"]["kind"], "billing_order")

    def test_book_requires_login(self):
        r = self.client.post(reverse("solutions:book", args=[self.package.slug]))
        self.assertEqual(r.status_code, 302)
        self.assertIn("/compte/login/", r["Location"])

    def test_fulfill_is_idempotent_adds_customer_role_and_notifies(self):
        order = services.create_order(self.user, [(self.package, "Acompte", Decimal("450"), 1)], kind=Order.Kind.DEPOSIT)
        services.fulfill_order(order, "pi_1")
        services.fulfill_order(order, "pi_1")
        order.refresh_from_db()
        self.assertEqual(order.status, Order.Status.PAID)
        self.assertTrue(has_role(self.user, "customer"))
        self.assertEqual(self.user.notifications.count(), 1)
        self.assertTrue(any("ventes@x.co" in m.to for m in mail.outbox))

    def test_webhook_session_completed_fulfills_and_records_payment(self):
        order = services.create_order(self.user, [(self.package, "Acompte", Decimal("450"), 1)], kind=Order.Kind.DEPOSIT)
        order.stripe_session_id = "cs_9"
        order.save()
        session = {"id": "cs_9", "mode": "payment", "payment_status": "paid", "payment_intent": "pi_9", "amount_total": 45000,
                   "currency": "cad", "metadata": {"kind": "billing_order", "order_id": str(order.pk), "user_id": str(self.user.pk),
                                                    "division": "software"}}
        evt = event("checkout.session.completed", session)
        with mock.patch("marketplace.views.construct_webhook_event", return_value=evt):
            for _ in range(2):  # Stripe peut renvoyer le même événement
                r = self.client.post("/paiement/webhook/", data=b"{}", content_type="application/json", HTTP_STRIPE_SIGNATURE="t=1,v1=x")
                self.assertEqual(r.status_code, 200)
        order.refresh_from_db()
        self.assertEqual(order.status, Order.Status.PAID)
        payment = Payment.objects.get()
        self.assertEqual((payment.amount, payment.source, payment.division, payment.order), (Decimal("450.00"), "platform", "software", order))
        self.assertTrue(Invoice.objects.filter(payment=payment, user=self.user).exists())

    def test_webhook_rejects_bad_signature(self):
        r = self.client.post("/paiement/webhook/", data=b"{}", content_type="application/json", HTTP_STRIPE_SIGNATURE="t=1,v1=faux")
        self.assertEqual(r.status_code, 400)


@STRIPE
class LedgerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("eleve", "eleve@x.co", "pw-Solide-123")

    def test_academy_order_payment_is_recorded(self):
        from marketplace.models import Order as AcademyOrder

        teacher = User.objects.create_user("prof", "prof@x.co", "pw-Solide-123", role="instructor")
        course = Course.objects.create(instructor=teacher, title="Django", price=Decimal("49"), is_published=True)
        academy = AcademyOrder.objects.create(user=self.user, total=Decimal("49"))
        academy.items.create(course=course, price=Decimal("49"))
        session = {"id": "cs_a", "mode": "payment", "payment_status": "paid", "payment_intent": "pi_a", "amount_total": 4900,
                   "currency": "cad", "metadata": {"order_id": str(academy.pk)}}
        payment = ledger.record_from_event(event("checkout.session.completed", session))
        self.assertEqual((payment.source, payment.user, payment.academy_order), ("academy", self.user, academy))
        self.assertIn("Django", payment.description)

    def test_membership_renewal_recorded_once(self):
        invoice = {"id": "in_1", "amount_paid": 999, "currency": "cad", "billing_reason": "subscription_cycle", "customer_email": "eleve@x.co",
                   "subscription": "sub_m", "subscription_details": {"metadata": {"kind": "membership", "user_id": str(self.user.pk)}}}
        ledger.record_from_event(event("invoice.paid", invoice))
        ledger.record_from_event(event("invoice.paid", invoice))
        payment = Payment.objects.get()
        self.assertEqual((payment.kind, payment.source, payment.amount), ("renewal", "membership", Decimal("9.99")))

    def test_new_api_invoice_shape(self):
        invoice = {"id": "in_2", "amount_paid": 2900, "currency": "cad", "billing_reason": "subscription_create",
                   "parent": {"subscription_details": {"subscription": "sub_x", "metadata": {"kind": "billing_subscription",
                                                                                                "user_id": str(self.user.pk), "division": "ai"}}}}
        payment = ledger.record_from_event(event("invoice.paid", invoice))
        self.assertEqual((payment.kind, payment.division, payment.user), ("subscription", "ai", self.user))

    def test_zero_amount_and_unknown_events_ignored(self):
        self.assertIsNone(ledger.record_from_event(event("invoice.paid", {"id": "in_0", "amount_paid": 0})))
        self.assertIsNone(ledger.record_from_event(event("customer.created", {"id": "cus_1"})))
        self.assertIsNone(ledger.record_from_event({"broken": True}))  # ne lève jamais d'erreur

    def test_charge_refunded_updates_payment(self):
        payment = Payment.objects.create(user=self.user, kind="one_time", amount=Decimal("100"), provider_reference="pi_r",
                                         payment_intent="pi_r", description="Forfait")
        charge = {"id": "ch_1", "payment_intent": "pi_r", "amount_refunded": 4000, "refunds": {"data": [{"id": "re_1"}]}}
        ledger.record_from_event(event("charge.refunded", charge))
        ledger.record_from_event(event("charge.refunded", charge))
        payment.refresh_from_db()
        self.assertEqual((payment.refunded_amount, payment.status), (Decimal("40.00"), "partially_refunded"))
        self.assertEqual(Payment.objects.filter(kind="refund").count(), 1)

    @mock.patch("billing.services.stripe.Refund.create", return_value=SimpleNamespace(id="re_full"))
    def test_refund_payment_full(self, refund):
        order = services.create_order(self.user, [(None, "Logiciel", Decimal("80"), 1)])
        payment = Payment.objects.create(user=self.user, kind="one_time", amount=Decimal("80"), provider_reference="pi_f",
                                         payment_intent="pi_f", order=order)
        services.refund_payment(payment)
        payment.refresh_from_db()
        order.refresh_from_db()
        self.assertEqual((payment.status, order.status), ("refunded", "refunded"))
        self.assertEqual(refund.call_args.kwargs["amount"], 8000)
        with self.assertRaises(ValueError):
            services.refund_payment(payment)

    def test_invoice_numbers_and_pdf_access(self):
        from billing.invoices import create_invoice

        p1 = Payment.objects.create(user=self.user, kind="one_time", amount=Decimal("10"), provider_reference="x1", description="A")
        p2 = Payment.objects.create(user=self.user, kind="one_time", amount=Decimal("20"), provider_reference="x2", description="B")
        i1, i2 = create_invoice(p1), create_invoice(p2)
        self.assertEqual(int(i2.number[-6:]), int(i1.number[-6:]) + 1)
        self.assertEqual(create_invoice(p1), i1)
        self.client.force_login(self.user)
        r = self.client.get(reverse("billing:invoice_pdf", args=[i1.number]))
        self.assertEqual(r["Content-Type"], "application/pdf")
        other = User.objects.create_user("autre", "autre@x.co", "pw-Solide-123")
        self.client.force_login(other)
        self.assertEqual(self.client.get(reverse("billing:invoice_pdf", args=[i1.number])).status_code, 404)


@STRIPE
class SubscriptionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("abonne", "abonne@x.co", "pw-Solide-123")
        self.plan = SubscriptionPlan.objects.create(name="Academy tout inclus", division="academy", price=Decimal("29"),
                                                    grants_academy=True)
        teacher = User.objects.create_user("prof", "prof@x.co", "pw-Solide-123", role="instructor")
        self.course = Course.objects.create(instructor=teacher, title="Docker", price=Decimal("99"), is_published=True)

    @mock.patch("billing.services.stripe.checkout.Session.create")
    def test_subscribe_starts_subscription_checkout(self, create):
        create.return_value = SimpleNamespace(id="cs_s", url="https://checkout.stripe.test/s")
        self.client.force_login(self.user)
        r = self.client.post(reverse("billing:subscribe", args=[self.plan.slug]))
        self.assertRedirects(r, "https://checkout.stripe.test/s", fetch_redirect_response=False)
        kwargs = create.call_args.kwargs
        self.assertEqual(kwargs["mode"], "subscription")
        self.assertEqual(kwargs["line_items"][0]["price_data"]["recurring"]["interval"], "month")

    def test_lifecycle_activation_renewal_cancellation(self):
        handle_event(event("customer.subscription.created", stripe_sub(self.user, self.plan)))
        sub = Subscription.objects.get()
        self.assertTrue(sub.is_active)
        self.assertTrue(has_role(self.user, "customer"))
        self.assertTrue(has_academy_access(self.user))
        enrollment = open_course(self.user, self.course)
        self.assertTrue(enrollment.via_membership)
        # renouvellement : la période avance, l'accès reste
        handle_event(event("customer.subscription.updated", stripe_sub(self.user, self.plan)))
        self.assertTrue(Enrollment.objects.filter(pk=enrollment.pk).exists())
        # annulation : l'accès expire, la progression reste en base
        handle_event(event("customer.subscription.deleted", stripe_sub(self.user, self.plan)))
        sub.refresh_from_db()
        self.assertEqual(sub.status, "canceled")
        self.assertFalse(Enrollment.objects.filter(pk=enrollment.pk).exists())
        self.assertTrue(Enrollment.all_objects.filter(pk=enrollment.pk).exists())

    def test_cannot_subscribe_twice(self):
        Subscription.objects.create(user=self.user, plan=self.plan, status="active", stripe_subscription_id="sub_a")
        with self.assertRaises(ValueError):
            services.start_subscription_checkout(self.user, self.plan)

    @mock.patch("billing.services.stripe.Subscription.modify")
    def test_cancel_and_resume(self, modify):
        sub = Subscription.objects.create(user=self.user, plan=self.plan, status="active", stripe_subscription_id="sub_b")
        self.client.force_login(self.user)
        self.client.post(reverse("billing:subscription_cancel", args=[sub.pk]))
        sub.refresh_from_db()
        self.assertTrue(sub.cancel_at_period_end)
        modify.assert_called_with("sub_b", cancel_at_period_end=True)
        self.client.post(reverse("billing:subscription_resume", args=[sub.pk]))
        sub.refresh_from_db()
        self.assertFalse(sub.cancel_at_period_end)

    def test_other_users_subscription_is_protected(self):
        sub = Subscription.objects.create(user=self.user, plan=self.plan, status="active", stripe_subscription_id="sub_c")
        intruder = User.objects.create_user("intrus", "intrus@x.co", "pw-Solide-123")
        self.client.force_login(intruder)
        self.assertEqual(self.client.post(reverse("billing:subscription_cancel", args=[sub.pk])).status_code, 404)

    def test_academy_open_requires_subscription(self):
        self.client.force_login(self.user)
        r = self.client.post(reverse("billing:academy_open", args=[self.course.slug]))
        self.assertRedirects(r, reverse("solutions:pricing"), fetch_redirect_response=False)
        Subscription.objects.create(user=self.user, plan=self.plan, status="active", stripe_subscription_id="sub_d")
        r = self.client.post(reverse("billing:academy_open", args=[self.course.slug]))
        self.assertRedirects(r, reverse("learning:course_home", args=[self.course.slug]), fetch_redirect_response=False)

    def test_expire_task(self):
        from django.utils import timezone

        from billing.tasks import expire_ended_subscriptions

        Subscription.objects.create(user=self.user, plan=self.plan, status="active", stripe_subscription_id="sub_e",
                                    cancel_at_period_end=True, current_period_end=timezone.now())
        self.assertEqual(expire_ended_subscriptions(), 1)


class SolutionsPagesTests(TestCase):
    def setUp(self):
        self.package = ServicePackage.objects.create(division="ai", name="Agent IA sur mesure", summary="Un agent", price=Decimal("3000"),
                                                     deliverables=["Analyse", "Agent"], is_featured=True)
        SubscriptionPlan.objects.create(name="Pro", division="software", price=Decimal("49"), features=["API"])

    def test_pricing_and_solutions_pages(self):
        r = self.client.get(reverse("solutions:pricing"))
        self.assertContains(r, "Agent IA sur mesure")
        self.assertContains(r, "Pro")
        self.assertContains(r, 'id="ai"')
        self.assertContains(self.client.get(reverse("solutions:home")), "Agent IA sur mesure")
        r = self.client.get(self.package.get_absolute_url())
        self.assertContains(r, '"@type": "Service"')

    @override_settings(SALES_EMAIL="ventes@x.co")
    def test_quote_request(self):
        data = {"name": "Ada", "email": "ada@x.co", "division": "ai", "package": self.package.pk, "budget": "2k-5k",
                "message": "Nous voulons un agent qui répond aux clients."}
        r = self.client.post(reverse("solutions:quote"), data)
        self.assertContains(r, "Merci")
        quote = QuoteRequest.objects.get()
        self.assertEqual((quote.division, quote.package), ("ai", self.package))
        self.assertTrue(any("Devis" in m.subject for m in mail.outbox))

    def test_quote_honeypot_and_short_message(self):
        data = {"name": "Bot", "email": "bot@x.co", "message": "Nous voulons un agent qui répond aux clients.", "website": "spam"}
        self.client.post(reverse("solutions:quote"), data)
        self.client.post(reverse("solutions:quote"), {"name": "A", "email": "a@x.co", "message": "court"})
        self.assertFalse(QuoteRequest.objects.exists())

    def test_quote_prefilled_from_package(self):
        r = self.client.get(reverse("solutions:quote"), {"forfait": self.package.slug})
        self.assertEqual(r.context["form"].initial["division"], "ai")


class RevenueDashboardTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user("patron", "patron@x.co", "pw-Solide-123", role="admin")
        user = User.objects.create_user("client", "client@x.co", "pw-Solide-123")
        Payment.objects.create(user=user, kind="one_time", amount=Decimal("2500"), provider_reference="pi_rev1", division="software",
                               description="Forfait application")
        Payment.objects.create(user=user, kind="refund", amount=Decimal("-500"), provider_reference="re_rev1", division="software")
        plan = SubscriptionPlan.objects.create(name="Pro annuel", division="ai", price=Decimal("1200"), interval="year")
        Subscription.objects.create(user=user, plan=plan, status="active", stripe_subscription_id="sub_rev")
        ServicePackage.objects.create(division="software", name="Site", summary="s", price=Decimal("2000"))

    @override_settings(REVENUE_MONTHLY_TARGET=Decimal("10000"))
    def test_context_numbers(self):
        from billing.admin_views import revenue_context

        ctx = revenue_context()
        self.assertEqual(ctx["revenue"], Decimal("2000.00"))
        self.assertEqual(ctx["progress"], 20)
        self.assertEqual(ctx["gap"], Decimal("8000.00"))
        self.assertEqual(ctx["packages_needed"], 4)
        self.assertEqual(ctx["mrr"], Decimal("100.00"))
        self.assertEqual(ctx["refunds"], Decimal("500"))

    def test_access(self):
        user = User.objects.create_user("eleve", "eleve@x.co", "pw-Solide-123")
        self.client.force_login(user)
        self.assertNotEqual(self.client.get(reverse("revenue_dashboard")).status_code, 200)
        self.client.force_login(self.admin)
        r = self.client.get(reverse("revenue_dashboard"))
        self.assertContains(r, "Objectif du mois")
        self.assertContains(r, "Forfait application")


class AnalyticsNumbersTests(TestCase):
    def test_quotes_ai_cost_automation_and_tickets(self):
        from billing.admin_views import revenue_context
        from solutions.models import QuoteRequest
        from support.models import SupportTicket

        user = User.objects.create_user("c", "c@x.co", "pw-Solide-123")
        QuoteRequest.objects.create(name="A", email="a@x.co", message="m" * 30, estimated_value=Decimal("3000"))
        QuoteRequest.objects.create(name="B", email="b@x.co", message="m" * 30, status="won")
        SupportTicket.objects.create(user=user, subject="Aide")
        ctx = revenue_context()
        self.assertEqual((ctx["quotes_open"], ctx["quotes_won"], ctx["pipeline"], ctx["open_tickets"]), (1, 1, Decimal("3000"), 1))
        self.assertEqual(ctx["ai_calls"], 0)
        self.assertEqual(ctx["executions"]["total"], 0)

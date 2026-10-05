from datetime import datetime, timezone
from decimal import Decimal
from types import SimpleNamespace
from unittest import mock

from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User
from courses.models import Course, Lesson, Module
from learning.models import Enrollment, LessonProgress
from marketplace import membership as ms
from marketplace.models import Membership
from marketplace.services import create_order, fulfill_order

PW = "pw-Solide-123"
KEY = override_settings(STRIPE_SECRET_KEY="sk_test_x")


def sub_obj(user, status="active", **extra):
    return {"id": "sub_1", "status": status, "cancel_at_period_end": False, "current_period_end": 1900000000,
            "metadata": {"kind": "membership", "user_id": str(user.pk)}, **extra}


class Base(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user("adm", "a@x.co", PW, role="admin")
        self.student = User.objects.create_user("eleve", "e@x.co", PW, email_verified=True)
        self.basic = Course.objects.create(instructor=self.admin, title="Variables", price="0", is_published=True, in_subscription=True)
        mod = Module.objects.create(course=self.basic, title="M", order=1)
        self.lesson = Lesson.objects.create(module=mod, title="Intro", kind="text", content="x", order=1)
        self.other = Course.objects.create(instructor=self.admin, title="Autre", price="0", is_published=True)


class MembershipTests(Base):
    def event(self, kind, **kw):
        return {"type": kind, "data": {"object": sub_obj(self.student, **kw)}}

    def test_active_subscription_opens_included_course_only(self):
        ms.handle_event(self.event("customer.subscription.created"))
        self.assertTrue(ms.has_active_membership(self.student))
        self.client.login(username="eleve", password=PW)
        r = self.client.post(reverse("marketplace:membership_open_course", args=[self.basic.slug]))
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.client.get(self.lesson.get_absolute_url()).status_code, 200)
        r = self.client.post(reverse("marketplace:membership_open_course", args=[self.other.slug]))
        self.assertEqual(r.status_code, 404)

    def test_no_subscription_no_access(self):
        self.client.login(username="eleve", password=PW)
        r = self.client.post(reverse("marketplace:membership_open_course", args=[self.basic.slug]))
        self.assertRedirects(r, reverse("marketplace:membership"), fetch_redirect_response=False)
        self.assertFalse(Enrollment.objects.exists())

    def test_lapse_hides_access_but_keeps_progress_and_return_restores(self):
        ms.handle_event(self.event("customer.subscription.created"))
        enr = ms.start_included_course(self.student, self.basic)
        LessonProgress.objects.create(enrollment=enr, lesson=self.lesson, completed=True)
        ms.handle_event(self.event("customer.subscription.deleted"))
        self.assertFalse(Enrollment.objects.exists())          # invisible
        self.assertEqual(Enrollment.all_objects.count(), 1)     # mais conservé
        self.client.login(username="eleve", password=PW)
        self.assertEqual(self.client.get(self.lesson.get_absolute_url()).status_code, 302)
        ms.handle_event(self.event("customer.subscription.updated"))
        self.assertEqual(Enrollment.objects.count(), 1)
        self.assertEqual(LessonProgress.objects.filter(completed=True).count(), 1)

    def test_start_again_after_lapse_revives_row(self):
        ms.handle_event(self.event("customer.subscription.created"))
        ms.start_included_course(self.student, self.basic)
        ms.handle_event(self.event("customer.subscription.deleted"))
        ms.handle_event(self.event("customer.subscription.created"))
        self.assertIsNotNone(ms.start_included_course(self.student, self.basic))
        self.assertEqual(Enrollment.all_objects.count(), 1)

    def test_other_events_and_other_subscriptions_ignored(self):
        self.assertFalse(ms.handle_event({"type": "customer.subscription.created", "data": {"object": {"id": "s", "metadata": {}}}}))
        self.assertFalse(ms.handle_event({"type": "invoice.paid", "data": {"object": {}}}))

    def test_past_due_is_not_active(self):
        ms.handle_event(self.event("customer.subscription.updated", status="past_due"))
        self.assertFalse(ms.has_active_membership(self.student))

    def test_buying_the_course_later_makes_access_permanent(self):
        self.basic.price = Decimal("20.00")
        self.basic.instructor = User.objects.create_user("prof", "p@x.co", PW, role="instructor")
        self.basic.save()
        ms.handle_event(self.event("customer.subscription.created"))
        ms.start_included_course(self.student, self.basic)
        ms.handle_event(self.event("customer.subscription.deleted"))
        fulfill_order(create_order(self.student, [self.basic]))
        enr = Enrollment.objects.get()
        self.assertFalse(enr.via_membership)
        self.assertIsNotNone(enr.order_item)

    def test_certificate_stays_verifiable_after_lapse(self):
        ms.handle_event(self.event("customer.subscription.created"))
        enr = ms.start_included_course(self.student, self.basic)
        enr.issue_certificate()
        ms.handle_event(self.event("customer.subscription.deleted"))
        r = self.client.get(reverse("learning:certificate_verify", args=[enr.certificate_code]))
        self.assertEqual(r.status_code, 200)


@KEY
class CheckoutTests(Base):
    def test_checkout_is_monthly_subscription_with_metadata(self):
        self.client.login(username="eleve", password=PW)
        with mock.patch("marketplace.membership.stripe.checkout.Session.create", return_value=SimpleNamespace(url="https://s.test")) as c:
            r = self.client.post(reverse("marketplace:membership_start"))
        self.assertEqual(r["Location"], "https://s.test")
        kw = c.call_args.kwargs
        self.assertEqual(kw["mode"], "subscription")
        self.assertEqual(kw["line_items"][0]["price_data"]["unit_amount"], 999)
        self.assertEqual(kw["subscription_data"]["metadata"]["kind"], "membership")

    @override_settings(REQUIRE_VERIFIED_EMAIL=True)
    def test_unverified_cannot_subscribe(self):
        self.student.email_verified = False
        self.student.save()
        self.client.login(username="eleve", password=PW)
        with mock.patch("marketplace.membership.stripe.checkout.Session.create") as c:
            self.client.post(reverse("marketplace:membership_start"))
        c.assert_not_called()

    def test_success_activates_from_stripe_session(self):
        self.client.login(username="eleve", password=PW)
        session = {"payment_status": "paid", "metadata": {"user_id": str(self.student.pk)}, "subscription": sub_obj(self.student)}
        with mock.patch("marketplace.membership.stripe.checkout.Session.retrieve", return_value=session):
            self.client.get(reverse("marketplace:membership_success") + "?session_id=cs_1")
        self.assertTrue(ms.has_active_membership(self.student))
        self.assertEqual(Membership.objects.get().current_period_end, datetime.fromtimestamp(1900000000, tz=timezone.utc))

    def test_someone_elses_session_rejected(self):
        self.client.login(username="eleve", password=PW)
        session = {"payment_status": "paid", "metadata": {"user_id": "9999"}, "subscription": sub_obj(self.student)}
        with mock.patch("marketplace.membership.stripe.checkout.Session.retrieve", return_value=session):
            self.client.get(reverse("marketplace:membership_success") + "?session_id=cs_1")
        self.assertFalse(Membership.objects.exists())

    def test_cancel_and_resume_call_stripe(self):
        Membership.objects.create(user=self.student, stripe_subscription_id="sub_1", status="active")
        self.client.login(username="eleve", password=PW)
        with mock.patch("marketplace.membership.stripe.Subscription.modify") as m:
            self.client.post(reverse("marketplace:membership_cancel"))
            self.client.post(reverse("marketplace:membership_cancel"), {"action": "resume"})
        self.assertEqual([c.kwargs["cancel_at_period_end"] for c in m.call_args_list], [True, False])

    def test_pages_render(self):
        self.assertContains(self.client.get(reverse("marketplace:membership")), "Variables")
        self.client.login(username="eleve", password=PW)
        self.assertContains(self.client.get(self.basic.get_absolute_url()), "Inclus dans l")

    def test_webhook_routes_membership_events(self):
        ev = {"type": "customer.subscription.created", "data": {"object": sub_obj(self.student)}}
        with override_settings(STRIPE_WEBHOOK_SECRET="w"), mock.patch("marketplace.views.construct_webhook_event", return_value=ev):
            r = self.client.post(reverse("marketplace:stripe_webhook"), b"{}", content_type="application/json", HTTP_STRIPE_SIGNATURE="x")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(ms.has_active_membership(self.student))

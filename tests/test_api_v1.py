"""API v1 : authentification, permissions, pagination, filtres, validation, erreurs uniformes, limitation du débit,
et chaque domaine (users, products, courses, orders, payments, subscriptions, agents, automation, notifications)."""
from decimal import Decimal
from types import SimpleNamespace
from unittest import mock

from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from accounts.models import User
from automation.models import AutomationExecution, Workflow, WorkflowStep
from billing.models import Order, Payment, Subscription, SubscriptionPlan
from catalog.models import Product
from courses.models import Course
from notifications.models import Notification

API = "/api/v1/"


class ApiTestCase(TestCase):
    def setUp(self):
        cache.clear()
        self.api = APIClient()
        self.user = User.objects.create_user("client", "client@x.co", "pw-Solide-123")

    def login(self, user=None):
        user = user or self.user
        r = self.api.post(API + "auth/login/", {"username": user.username, "password": "pw-Solide-123"}, format="json")
        self.assertEqual(r.status_code, 200, r.content)
        self.api.credentials(HTTP_AUTHORIZATION=f"Bearer {r.json()['token']}")
        return r


class AuthTests(ApiTestCase):
    def test_root_lists_endpoints(self):
        self.assertIn("products", self.api.get(API).json()["endpoints"])

    def test_login_me_logout(self):
        self.login()
        me = self.api.get(API + "users/me/").json()
        self.assertEqual(me["username"], "client")
        self.assertIn("user", me["roles"])
        r = self.api.patch(API + "users/me/", {"first_name": "Ada", "role": "admin"}, format="json")
        self.assertEqual(r.json()["first_name"], "Ada")
        self.user.refresh_from_db()
        self.assertEqual(self.user.role, "student")  # le rôle n'est pas modifiable par l'API
        self.assertEqual(self.api.post(API + "auth/logout/").status_code, 204)
        self.assertEqual(self.api.get(API + "users/me/").status_code, 401)

    def test_bad_password_uniform_error(self):
        r = self.api.post(API + "auth/login/", {"username": "client", "password": "faux"}, format="json")
        self.assertEqual(r.status_code, 401)

    def test_register_validation_and_success(self):
        r = self.api.post(API + "auth/register/", {"username": "x", "email": "pas-un-courriel", "password": "123"}, format="json")
        self.assertEqual(r.status_code, 400)
        error = r.json()["error"]
        self.assertEqual(error["code"], "validation_error")
        self.assertIn("email", error["details"])
        r = self.api.post(API + "auth/register/", {"username": "nouveau", "email": "nouveau@x.co", "password": "Tres-Solide-2026"},
                          format="json")
        self.assertEqual(r.status_code, 201)
        self.assertTrue(r.json()["token"])

    def test_not_authenticated_error_format(self):
        r = self.api.get(API + "orders/")
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["error"]["code"], "not_authenticated")

    def test_not_found_error_format(self):
        r = self.api.get(API + "products/inconnu/")
        self.assertEqual(r.json()["error"]["code"], "not_found")

    def test_rate_limiting(self):
        from rest_framework.throttling import SimpleRateThrottle

        with mock.patch.object(SimpleRateThrottle, "THROTTLE_RATES", {"anon": "2/min", "user": "100/min", "auth": "100/min"}):
            codes = [self.api.get(API + "courses/").status_code for _ in range(3)]
        self.assertEqual(codes, [200, 200, 429])
        cache.clear()

    def test_users_list_staff_only(self):
        self.login()
        self.assertEqual(self.api.get(API + "users/").status_code, 403)
        staff = User.objects.create_user("equipe", "equipe@x.co", "pw-Solide-123", role="staff")
        self.api.credentials()
        self.login(staff)
        self.assertEqual(self.api.get(API + "users/", {"q": "client"}).json()["count"], 1)


class CatalogApiTests(ApiTestCase):
    def setUp(self):
        super().setUp()
        p = Product.objects.create(name="YouTube Uploader", product_type="api", status="live", tagline="Vidéos")
        SubscriptionPlan.objects.create(name="Pro", division="software", product=p, price=Decimal("19"))
        Product.objects.create(name="Brouillon", status="draft")
        teacher = User.objects.create_user("prof", "prof@x.co", "pw-Solide-123", role="instructor")
        for i in range(25):
            Course.objects.create(instructor=teacher, title=f"Cours {i}", price=Decimal("0" if i % 2 else "49"), is_published=True)

    def test_products_public_filters_and_plans(self):
        r = self.api.get(API + "products/").json()
        self.assertEqual([p["name"] for p in r["results"]], ["YouTube Uploader"])
        self.assertEqual(self.api.get(API + "products/", {"type": "saas"}).json()["count"], 0)
        self.assertEqual(self.api.get(API + "products/youtube-uploader/plans/").json()[0]["price"], "19.00")
        self.assertEqual(self.api.get(API + "plans/", {"division": "software"}).json()["count"], 1)

    def test_courses_pagination_and_filter(self):
        r = self.api.get(API + "courses/").json()
        self.assertEqual((r["count"], len(r["results"])), (25, 20))
        self.assertEqual(len(self.api.get(API + "courses/", {"page_size": 5}).json()["results"]), 5)
        self.assertEqual(len(self.api.get(API + "courses/", {"page_size": 1000}).json()["results"]), 25)
        self.assertEqual(self.api.get(API + "courses/", {"free": "1"}).json()["count"], 12)


class AccountDataApiTests(ApiTestCase):
    def setUp(self):
        super().setUp()
        other = User.objects.create_user("autre", "autre@x.co", "pw-Solide-123")
        Order.objects.create(user=self.user, total=Decimal("450"), status="paid")
        Order.objects.create(user=other, total=Decimal("999"))
        Payment.objects.create(user=self.user, kind="one_time", amount=Decimal("450"), provider_reference="pi_api")
        Payment.objects.create(user=other, kind="one_time", amount=Decimal("999"), provider_reference="pi_other")
        self.plan = SubscriptionPlan.objects.create(name="Pro", division="ai", price=Decimal("29"))
        self.sub = Subscription.objects.create(user=self.user, plan=self.plan, status="active", stripe_subscription_id="sub_api")
        Notification.objects.create(user=self.user, title="Bienvenue")
        self.login()

    def test_only_own_data(self):
        self.assertEqual(self.api.get(API + "orders/").json()["count"], 1)
        self.assertEqual(self.api.get(API + "payments/").json()["results"][0]["amount"], "450.00")
        self.assertEqual(self.api.get(API + "orders/", {"status": "pending"}).json()["count"], 0)

    @override_settings(STRIPE_SECRET_KEY="sk_test_fake")
    @mock.patch("billing.services.stripe.Subscription.modify")
    def test_subscription_cancel_resume_and_conflicts(self, modify):
        r = self.api.post(API + f"subscriptions/{self.sub.pk}/cancel/")
        self.assertTrue(r.json()["cancel_at_period_end"])
        self.assertEqual(self.api.post(API + f"subscriptions/{self.sub.pk}/resume/").status_code, 200)
        r = self.api.post(API + "subscriptions/checkout/", {"plan": self.plan.slug}, format="json")
        self.assertEqual((r.status_code, r.json()["error"]["code"]), (409, "conflict"))

    @override_settings(STRIPE_SECRET_KEY="sk_test_fake")
    @mock.patch("billing.services.stripe.checkout.Session.create", return_value=SimpleNamespace(id="cs", url="https://pay.test/cs"))
    def test_subscription_checkout(self, _):
        plan = SubscriptionPlan.objects.create(name="Max", division="ai", price=Decimal("99"))
        r = self.api.post(API + "subscriptions/checkout/", {"plan": plan.slug}, format="json")
        self.assertEqual(r.json()["checkout_url"], "https://pay.test/cs")

    def test_notifications(self):
        r = self.api.get(API + "notifications/", {"unread": "1"}).json()
        self.assertEqual(r["count"], 1)
        self.assertEqual(self.api.post(API + "notifications/read-all/").json()["updated"], 1)


class AgentAutomationApiTests(ApiTestCase):
    def setUp(self):
        super().setUp()
        from tests.test_agents import make_agent

        self.agent = make_agent()
        self.login()

    def test_agent_conversation(self):
        self.assertEqual(self.api.get(API + "agents/").json()["count"], 1)
        r = self.api.post(API + f"agents/{self.agent.slug}/conversations/", {"content": "Bonjour"}, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()["reply"]["status"], "done")
        conv_id = r.json()["conversation"]["id"]
        r = self.api.post(API + f"conversations/{conv_id}/messages/", {"content": ""}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.api.get(API + f"conversations/{conv_id}/messages/").json()["count"], 2)

    def test_workflow_crud_and_run(self):
        r = self.api.post(API + "automation/workflows/", {"name": "API", "trigger_type": "manual", "status": "active"}, format="json")
        self.assertEqual(r.status_code, 201)
        wf = Workflow.objects.get()
        self.assertEqual(wf.owner, self.user)
        WorkflowStep.objects.create(workflow=wf, position=1, action="log", config={"message": "ok"})
        r = self.api.post(API + f"automation/workflows/{wf.pk}/run/", {"payload": {"a": 1}}, format="json")
        self.assertEqual(r.json()["status"], "succeeded")
        self.assertEqual(self.api.get(API + "automation/executions/", {"status": "succeeded"}).json()["count"], 1)
        other = User.objects.create_user("autre", "autre@x.co", "pw-Solide-123")
        foreign = Workflow.objects.create(owner=other, name="Secret")
        self.assertEqual(self.api.get(API + f"automation/workflows/{foreign.pk}/").status_code, 404)
        self.assertEqual(AutomationExecution.objects.count(), 1)


class LegacyApiTests(ApiTestCase):
    def test_old_api_keeps_its_format(self):
        r = self.api.get("/api/me/")
        self.assertIn("detail", r.json())

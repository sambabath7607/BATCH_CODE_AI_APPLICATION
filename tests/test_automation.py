"""Batch Automation : moteur (conditions, actions, gabarits, nouvelles tentatives), intégrations (SSRF, secrets chiffrés),
déclencheurs (manuel, webhook signé, événement, planifié), quotas et pages."""
import hashlib
import hmac
import json
from datetime import timedelta
from unittest import mock

from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from automation import engine, services
from automation.integrations.http import UnsafeURL, check_url
from automation.models import AutomationExecution, Integration, Workflow, WorkflowStep
from automation.tasks import retry_failed_executions, run_scheduled_workflows


def make_workflow(owner, trigger="manual", status="active", **kwargs):
    return Workflow.objects.create(owner=owner, name="Relance", trigger_type=trigger, status=status, **kwargs)


class EngineTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("auto", "auto@x.co", "pw-Solide-123")

    def test_render_and_lookup(self):
        ctx = {"payload": {"total": 120, "client": {"nom": "Ada"}}, "steps": {}}
        self.assertEqual(engine.render("Bonjour {{ payload.client.nom }} ({{ payload.total }} $)", ctx), "Bonjour Ada (120 $)")
        self.assertEqual(engine.render("{{ payload.total }}", ctx), 120)  # le type est conservé
        self.assertEqual(engine.render({"a": ["{{ payload.inconnu }}"]}, ctx), {"a": [""]})

    def test_condition_stop_and_email_action(self):
        wf = make_workflow(self.owner)
        WorkflowStep.objects.create(workflow=wf, position=1, kind="condition", condition_field="payload.total",
                                    condition_operator="gt", condition_value="100")
        WorkflowStep.objects.create(workflow=wf, position=2, action="send_email",
                                    config={"to": "chef@x.co", "subject": "Grosse vente", "body": "Total {{ payload.total }}"})
        ok = services.trigger(wf, "manual", {"total": 150})
        ok.refresh_from_db()
        self.assertEqual(ok.status, "succeeded")
        self.assertEqual(mail.outbox[-1].body, "Total 150")
        stopped = services.trigger(wf, "manual", {"total": 50})
        stopped.refresh_from_db()
        self.assertEqual(stopped.status, "stopped")
        self.assertEqual(len(mail.outbox), 1)
        self.assertTrue(stopped.logs.filter(message__icontains="fausse").exists())

    def test_condition_skip_next_and_set_value(self):
        wf = make_workflow(self.owner)
        WorkflowStep.objects.create(workflow=wf, position=1, kind="condition", condition_field="payload.vip",
                                    condition_operator="exists", on_false="skip_next")
        WorkflowStep.objects.create(workflow=wf, position=2, action="set_value", config={"remise": 20})
        WorkflowStep.objects.create(workflow=wf, position=3, action="log", config={"message": "fin"})
        ex = services.trigger(wf, "manual", {})
        ex.refresh_from_db()
        self.assertEqual(ex.status, "succeeded")
        self.assertNotIn("2", ex.context["steps"])
        self.assertIn("3", ex.context["steps"])

    def test_retryable_failure_then_retry_and_final_failure(self):
        integration = Integration.objects.create(owner=self.owner, name="Hook", kind="webhook", config={"url": "https://hooks.example.com/x"})
        wf = make_workflow(self.owner, max_retries=1)
        WorkflowStep.objects.create(workflow=wf, position=1, action="http_request", integration=integration)
        response = mock.Mock(status_code=503)
        with mock.patch("automation.integrations.http.check_url"), \
                mock.patch("automation.integrations.http.requests.request", return_value=response):
            ex = services.trigger(wf, "manual", {})
            ex.refresh_from_db()
            self.assertEqual((ex.status, ex.attempts), ("retrying", 1))
            AutomationExecution.objects.filter(pk=ex.pk).update(next_retry_at=timezone.now() - timedelta(seconds=1))
            self.assertEqual(retry_failed_executions(), 1)
        ex.refresh_from_db()
        self.assertEqual((ex.status, ex.attempts), ("failed", 2))
        self.assertTrue(self.owner.notifications.filter(title__icontains="échec").exists())

    def test_client_error_is_not_retried(self):
        integration = Integration.objects.create(owner=self.owner, name="Hook", kind="webhook", config={"url": "https://hooks.example.com/x"})
        wf = make_workflow(self.owner)
        WorkflowStep.objects.create(workflow=wf, position=1, action="http_request", integration=integration)
        with mock.patch("automation.integrations.http.check_url"), \
                mock.patch("automation.integrations.http.requests.request", return_value=mock.Mock(status_code=400)):
            ex = services.trigger(wf, "manual", {})
        ex.refresh_from_db()
        self.assertEqual(ex.status, "failed")

    def test_slack_uses_encrypted_secret(self):
        integration = Integration(owner=self.owner, name="Slack", kind="slack")
        integration.set_secret("https://hooks.slack.com/services/T/B/X")
        integration.save()
        self.assertNotIn("hooks.slack.com", integration.encrypted_secret)
        wf = make_workflow(self.owner)
        WorkflowStep.objects.create(workflow=wf, position=1, action="post_message", integration=integration, config={"text": "Vente !"})
        response = mock.Mock(status_code=200)
        response.json.side_effect = ValueError
        response.text = "ok"
        with mock.patch("automation.integrations.http.check_url"), \
                mock.patch("automation.integrations.http.requests.request", return_value=response) as req:
            ex = services.trigger(wf, "manual", {})
        ex.refresh_from_db()
        self.assertEqual(ex.status, "succeeded")
        self.assertEqual(req.call_args.args[1], "https://hooks.slack.com/services/T/B/X")
        self.assertFalse(req.call_args.kwargs["allow_redirects"])

    def test_ai_agent_action(self):
        from tests.test_agents import make_agent

        agent = make_agent()
        wf = make_workflow(self.owner)
        WorkflowStep.objects.create(workflow=wf, position=1, action="ai_agent", config={"agent": agent.slug, "prompt": "Résume {{ payload.texte }}"})
        ex = services.trigger(wf, "manual", {"texte": "un long texte"})
        ex.refresh_from_db()
        self.assertIn("un long texte", ex.context["steps"]["1"]["text"])


class SecurityTests(TestCase):
    def test_ssrf_blocked(self):
        for url in ("http://127.0.0.1/", "http://localhost:8000/", "http://169.254.169.254/latest/meta-data/",
                    "http://10.0.0.5/", "ftp://example.com/", "http://user:pw@example.com/"):
            with self.assertRaises(UnsafeURL, msg=url):
                check_url(url)

    @mock.patch("automation.integrations.http.socket.getaddrinfo", return_value=[(2, 1, 6, "", ("93.184.216.34", 443))])
    def test_public_url_allowed(self, _):
        self.assertEqual(check_url("https://example.com/hook"), "https://example.com/hook")


class TriggerTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("auto", "auto@x.co", "pw-Solide-123")

    def _hook(self, wf, body, signature=None):
        headers = {"HTTP_X_BATCH_SIGNATURE": signature} if signature else {}
        return self.client.post(reverse("automation:hook", args=[wf.webhook_token]), data=body, content_type="application/json", **headers)

    def test_webhook_trigger_with_signature(self):
        wf = make_workflow(self.owner, trigger="webhook", require_signature=True)
        WorkflowStep.objects.create(workflow=wf, position=1, action="log", config={"message": "{{ payload.id }}"})
        body = json.dumps({"id": 7}).encode()
        self.assertEqual(self._hook(wf, body).status_code, 403)
        self.assertEqual(self._hook(wf, body, "sha256=faux").status_code, 403)
        sig = "sha256=" + hmac.new(wf.webhook_secret.encode(), body, hashlib.sha256).hexdigest()
        r = self._hook(wf, body, sig)
        self.assertEqual(r.status_code, 202)
        self.assertEqual(AutomationExecution.objects.get().payload, {"id": 7})

    def test_webhook_unknown_or_paused(self):
        self.assertEqual(self.client.post(reverse("automation:hook", args=["inconnu"])).status_code, 404)
        wf = make_workflow(self.owner, trigger="webhook", status="paused")
        self.assertEqual(self._hook(wf, b"{}").status_code, 409)

    def test_event_trigger_scoped_to_owner(self):
        mine = make_workflow(self.owner, trigger="event", event_name="billing.order.paid")
        WorkflowStep.objects.create(workflow=mine, position=1, action="log", config={"message": "ok"})
        stranger = User.objects.create_user("autre", "autre@x.co", "pw-Solide-123")
        self.assertEqual(services.emit("billing.order.paid", {"total": 1}, stranger), [])
        self.assertEqual(len(services.emit("billing.order.paid", {"total": 1}, self.owner)), 1)
        staff = User.objects.create_user("equipe", "equipe@x.co", "pw-Solide-123", role="staff")
        team = make_workflow(staff, trigger="event", event_name="billing.order.paid")
        self.assertEqual({e.workflow for e in services.emit("billing.order.paid", {}, stranger)}, {team})

    def test_scheduled_workflow_runs_and_reschedules(self):
        wf = make_workflow(self.owner, trigger="schedule", schedule_minutes=60)
        WorkflowStep.objects.create(workflow=wf, position=1, action="log", config={"message": "tick"})
        self.assertEqual(run_scheduled_workflows(), 1)
        wf.refresh_from_db()
        self.assertGreater(wf.next_run_at, timezone.now() + timedelta(minutes=50))
        self.assertEqual(run_scheduled_workflows(), 0)

    @override_settings(AUTOMATION_FREE_RUNS_PER_MONTH=1)
    def test_monthly_quota(self):
        wf = make_workflow(self.owner)
        services.trigger(wf, "manual", {})
        with self.assertRaises(services.QuotaReached):
            services.trigger(wf, "manual", {})


class AutomationPagesTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("auto", "auto@x.co", "pw-Solide-123")

    def test_public_pages(self):
        for name in ("automation:home", "automation:workflows", "automation:integrations", "automation:solutions"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_create_workflow_with_steps_and_run(self):
        self.client.force_login(self.owner)
        data = {"name": "Nouveau client", "trigger_type": "manual", "max_retries": 2, "status": "active",
                "steps-TOTAL_FORMS": "1", "steps-INITIAL_FORMS": "0", "steps-MIN_NUM_FORMS": "0", "steps-MAX_NUM_FORMS": "30",
                "steps-0-position": "1", "steps-0-kind": "action", "steps-0-action": "log", "steps-0-config": '{"message": "salut"}',
                "steps-0-on_false": "stop"}
        r = self.client.post(reverse("automation:workflow_new"), data)
        wf = Workflow.objects.get()
        self.assertRedirects(r, wf.get_absolute_url())
        self.assertEqual(wf.steps.get().config, {"message": "salut"})
        r = self.client.post(reverse("automation:workflow_run", args=[wf.pk]), {"payload": '{"a": 1}'})
        ex = AutomationExecution.objects.get()
        self.assertRedirects(r, reverse("automation:execution", args=[ex.pk]))
        self.assertContains(self.client.get(reverse("automation:execution", args=[ex.pk])), "Réussie")

    def test_invalid_json_config_rejected(self):
        self.client.force_login(self.owner)
        data = {"name": "X", "trigger_type": "manual", "max_retries": 1, "status": "draft",
                "steps-TOTAL_FORMS": "1", "steps-INITIAL_FORMS": "0", "steps-MIN_NUM_FORMS": "0", "steps-MAX_NUM_FORMS": "30",
                "steps-0-position": "1", "steps-0-kind": "action", "steps-0-action": "log", "steps-0-config": "{pas du json",
                "steps-0-on_false": "stop"}
        r = self.client.post(reverse("automation:workflow_new"), data)
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Workflow.objects.exists())

    def test_other_users_workflow_hidden(self):
        wf = make_workflow(self.owner)
        other = User.objects.create_user("autre", "autre@x.co", "pw-Solide-123")
        self.client.force_login(other)
        self.assertEqual(self.client.get(wf.get_absolute_url()).status_code, 404)
        self.assertEqual(self.client.post(reverse("automation:workflow_run", args=[wf.pk])).status_code, 404)

    def test_integration_form_encrypts_secret(self):
        self.client.force_login(self.owner)
        self.client.post(reverse("automation:integration_new"), {"name": "Mon Slack", "kind": "slack", "config": "",
                                                                  "secret": "https://hooks.slack.com/x", "is_active": "on"})
        integration = Integration.objects.get()
        self.assertEqual(integration.get_secret(), "https://hooks.slack.com/x")
        self.assertNotContains(self.client.get(reverse("automation:integration_edit", args=[integration.pk])), "hooks.slack.com/x")

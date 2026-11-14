"""Batch AI : fournisseurs (factice, Anthropic et OpenAI simulés), accès, limites, outils, consommation, pages."""
from decimal import Decimal
from types import SimpleNamespace
from unittest import mock

from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User
from agents import services
from agents.models import AgentConfiguration, AgentKnowledge, AgentTool, AIAgent, AIConversation, AIMessage, AIModel, AIProvider, AIUsage
from agents.providers import CompletionRequest, ProviderNotConfigured, ToolSpec, get_provider
from billing.models import Subscription, SubscriptionPlan
from catalog.models import Product


def make_agent(kind="fake", **kwargs):
    provider = AIProvider.objects.create(name=kind, slug=kind, kind=kind, api_key_env="TEST_AI_KEY")
    model = AIModel.objects.create(provider=provider, name="Modèle", model_id="claude-opus-5-5",
                                   input_cost_per_mtok=Decimal("4"), output_cost_per_mtok=Decimal("20"))
    defaults = {"name": "Assistant ventes", "system_prompt": "Tu aides les clients.", "model": model, "status": AIAgent.Status.LIVE}
    defaults.update(kwargs)
    return AIAgent.objects.create(**defaults)


class ProviderTests(TestCase):
    def test_fake_provider_and_tool_loop(self):
        agent = make_agent()
        req = CompletionRequest(model_id="x", system="s", messages=[{"role": "user", "content": "bonjour outil:current_datetime"}],
                                run_tool=lambda name, params: "2026-11-11")
        result = get_provider(agent.model.provider).complete(req)
        self.assertIn("2026-11-11", result.text)
        self.assertEqual(result.tool_calls[0]["name"], "current_datetime")

    def test_anthropic_without_key_is_not_configured(self):
        agent = make_agent("anthropic")
        with self.assertRaises(ProviderNotConfigured):
            get_provider(agent.model.provider).complete(CompletionRequest(model_id="claude-opus-5-5", system="s", messages=[]))

    @override_settings(TEST_AI_KEY="sk-ant-test")
    def test_anthropic_request_shape_and_tool_round(self):
        agent = make_agent("anthropic")
        tool_use = SimpleNamespace(type="tool_use", id="tu_1", name="current_datetime", input={})
        first = SimpleNamespace(stop_reason="tool_use", content=[tool_use], usage=SimpleNamespace(input_tokens=100, output_tokens=20))
        final = SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(type="text", text="Il est midi.")],
                                usage=SimpleNamespace(input_tokens=150, output_tokens=10))
        client = mock.MagicMock()
        client.beta.messages.create.side_effect = [first, final]
        with mock.patch("agents.providers.anthropic.anthropic.Anthropic", return_value=client):
            req = CompletionRequest(model_id="claude-opus-5-5", system="s", messages=[{"role": "user", "content": "Heure ?"}],
                                    tools=[ToolSpec("current_datetime", "Heure", {"type": "object", "properties": {}})],
                                    run_tool=lambda n, p: "12:00")
            result = get_provider(agent.model.provider).complete(req)
        self.assertEqual((result.text, result.input_tokens, result.output_tokens), ("Il est midi.", 250, 30))
        kwargs = client.beta.messages.create.call_args_list[0].kwargs
        self.assertEqual(kwargs["output_config"], {"effort": "medium"})
        self.assertNotIn("temperature", kwargs)
        self.assertNotIn("thinking", kwargs)
        second = client.beta.messages.create.call_args_list[1].kwargs["messages"]
        self.assertEqual(second[-1]["content"][0]["type"], "tool_result")  # tous les résultats dans un seul message

    @override_settings(TEST_AI_KEY="sk-ant-test")
    def test_anthropic_refusal(self):
        agent = make_agent("anthropic")
        client = mock.MagicMock()
        client.beta.messages.create.return_value = SimpleNamespace(stop_reason="refusal", content=[],
                                                                   usage=SimpleNamespace(input_tokens=5, output_tokens=0))
        with mock.patch("agents.providers.anthropic.anthropic.Anthropic", return_value=client):
            result = get_provider(agent.model.provider).complete(CompletionRequest(model_id="m", system="s", messages=[]))
        self.assertTrue(result.refused)

    @override_settings(TEST_AI_KEY="sk-test")
    def test_openai_compatible_request(self):
        agent = make_agent("openai_compatible")
        agent.model.provider.base_url = "https://llm.example.com/v1"
        agent.model.provider.save()
        response = mock.Mock(status_code=200)
        response.json.return_value = {"choices": [{"message": {"content": "Salut"}, "finish_reason": "stop"}],
                                      "usage": {"prompt_tokens": 7, "completion_tokens": 2}}
        with mock.patch("agents.providers.openai.requests.post", return_value=response) as post:
            result = get_provider(agent.model.provider).complete(
                CompletionRequest(model_id="m", system="s", messages=[{"role": "user", "content": "x"}], temperature=0.2))
        self.assertEqual(result.text, "Salut")
        self.assertEqual(post.call_args.args[0], "https://llm.example.com/v1/chat/completions")
        self.assertEqual(post.call_args.kwargs["headers"]["Authorization"], "Bearer sk-test")

    def test_inactive_provider_refused(self):
        agent = make_agent()
        agent.model.provider.is_active = False
        with self.assertRaises(ProviderNotConfigured):
            get_provider(agent.model.provider)


@override_settings(AI_FREE_MESSAGES_PER_DAY=2)
class AgentServiceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("client", "client@x.co", "pw-Solide-123")
        self.agent = make_agent()
        AgentConfiguration.objects.create(agent=self.agent, effort="low")
        AgentKnowledge.objects.create(agent=self.agent, title="Horaires", content="Ouvert du lundi au vendredi.")
        tool = AgentTool.objects.create(name="Heure", slug="current_datetime", description="Heure", handler="current_datetime")
        self.agent.tools.add(tool)

    def test_conversation_reply_usage_and_cost(self):
        conv = services.start_conversation(self.user, self.agent)
        reply = services.post_user_message(conv, "Quelle heure ? outil:current_datetime")
        reply.refresh_from_db()
        self.assertEqual(reply.status, "done")
        self.assertIn("Résultat de l'outil", reply.content)
        usage = AIUsage.objects.get()
        self.assertTrue(usage.success)
        self.assertGreater(usage.input_tokens, 0)
        self.assertEqual(usage.cost, self.agent.model.cost(usage.input_tokens, usage.output_tokens))
        self.assertEqual(conv.messages.count(), 2)
        conv.refresh_from_db()
        self.assertTrue(conv.title.startswith("Quelle heure"))

    def test_system_prompt_wraps_knowledge(self):
        prompt = services.build_system_prompt(self.agent)
        self.assertIn("<connaissances>", prompt)
        self.assertIn("Ouvert du lundi", prompt)

    def test_daily_limit_and_subscription_lifts_it(self):
        conv = services.start_conversation(self.user, self.agent)
        services.post_user_message(conv, "un")
        services.post_user_message(conv, "deux")
        with self.assertRaises(services.AgentLimitReached):
            services.post_user_message(conv, "trois")
        product = Product.objects.create(name="Assistant ventes Pro", status="live")
        self.agent.product = product
        self.agent.save()
        plan = SubscriptionPlan.objects.create(name="Pro", division="ai", product=product, price=Decimal("29"))
        Subscription.objects.create(user=self.user, plan=plan, status="active", stripe_subscription_id="sub_ai")
        self.assertIsNone(services.remaining_messages(self.user, self.agent))
        services.post_user_message(conv, "trois")

    def test_subscribers_only_and_drafts(self):
        self.agent.access = AIAgent.Access.SUBSCRIBERS
        self.agent.save()
        with self.assertRaises(services.AgentAccessDenied):
            services.start_conversation(self.user, self.agent)
        self.agent.access, self.agent.status = AIAgent.Access.PUBLIC, AIAgent.Status.DRAFT
        self.agent.save()
        with self.assertRaises(services.AgentAccessDenied):
            services.start_conversation(self.user, self.agent)

    def test_provider_error_is_logged_and_shown(self):
        from agents.providers import ProviderError

        conv = services.start_conversation(self.user, self.agent)
        with mock.patch("agents.providers.fake.FakeProvider.complete", side_effect=ProviderError("panne", retryable=True)):
            reply = services.post_user_message(conv, "bonjour")
        reply.refresh_from_db()
        self.assertEqual((reply.status, reply.role), ("error", "error"))
        self.assertFalse(AIUsage.objects.get().success)

    def test_empty_message_refused(self):
        conv = services.start_conversation(self.user, self.agent)
        with self.assertRaises(ValueError):
            services.post_user_message(conv, "   ")


class AgentPagesTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("client", "client@x.co", "pw-Solide-123")
        self.agent = make_agent(category="copilots", tagline="Votre copilote")

    def test_public_pages(self):
        self.assertContains(self.client.get(reverse("agents:home")), "Assistant ventes")
        r = self.client.get(reverse("agents:list", args=["copilots"]))
        self.assertContains(r, "Assistant ventes")
        self.assertNotContains(self.client.get(reverse("agents:list", args=["agents"])), "Assistant ventes")
        self.assertContains(self.client.get(self.agent.get_absolute_url()), "Se connecter")

    def test_chat_flow_with_json(self):
        self.client.force_login(self.user)
        r = self.client.post(reverse("agents:start", args=[self.agent.slug]), {"message": "Bonjour"})
        conv = AIConversation.objects.get()
        self.assertRedirects(r, conv.get_absolute_url())
        self.assertContains(self.client.get(conv.get_absolute_url()), "Bonjour")
        r = self.client.post(reverse("agents:send", args=[self.agent.slug, conv.pk]), {"message": "Encore"}, HTTP_ACCEPT="application/json")
        data = r.json()
        self.assertEqual(data["status"], "done")
        r = self.client.get(reverse("agents:status", args=[self.agent.slug, conv.pk]), {"message": data["id"]})
        self.assertEqual(r.json()["id"], data["id"])

    def test_conversation_private(self):
        conv = AIConversation.objects.create(user=self.user, agent=self.agent)
        other = User.objects.create_user("autre", "autre@x.co", "pw-Solide-123")
        self.client.force_login(other)
        self.assertEqual(self.client.get(conv.get_absolute_url()).status_code, 404)
        self.assertEqual(self.client.post(reverse("agents:send", args=[self.agent.slug, conv.pk]), {"message": "x"}).status_code, 404)

    def test_delete_conversation(self):
        conv = AIConversation.objects.create(user=self.user, agent=self.agent)
        AIMessage.objects.create(conversation=conv, role="user", content="x")
        self.client.force_login(self.user)
        self.client.post(reverse("agents:delete", args=[self.agent.slug, conv.pk]))
        self.assertFalse(AIConversation.objects.exists())

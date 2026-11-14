"""Lot 4 : pont signé vers le service YouTube Uploader (O3, O4), produit en Bêta (V1, V2), tarifs (V3), retour après
paiement (V4). Le service et Stripe sont simulés : aucun appel réseau."""
import hashlib
import hmac
import importlib
import json
import time
from datetime import timedelta
from io import StringIO
from unittest import mock

import requests
from django.apps import apps as django_apps
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from billing import ponts, services, tasks
from billing.models import Subscription, SubscriptionPlan, YoutubeBridge
from catalog.models import Product

SECRET = "secret-de-test"
PONT = override_settings(PONT_SECRET=SECRET, PONT_URL="https://service.test/pont/", STRIPE_SECRET_KEY="sk_test_fake")


def stripe_sub(user, plan, status="active", sub_id="sub_1", cancel=False):
    return {"id": sub_id, "status": status, "cancel_at_period_end": cancel, "customer": "cus_1",
            "current_period_end": int(time.time()) + 30 * 86400,
            "metadata": {"kind": "billing_subscription", "user_id": str(user.pk), "plan_id": str(plan.pk), "division": plan.division}}


def reponse(status=200, **donnees):
    return mock.Mock(status_code=status, json=mock.Mock(return_value=donnees or {"resultat": "pro_active", "compte_cree": False}))


class Base(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("ana", "ana@x.co", "pw-Solide-123")
        self.product = Product.objects.create(name="YouTube Uploader", slug="youtube-uploader", product_type="api", status="beta")
        self.plan = SubscriptionPlan.objects.create(name="Créateur", division="software", product=self.product, price=19)
        self.autre = SubscriptionPlan.objects.create(name="Academy", division="academy", price=29)


@PONT
class PontTests(Base):
    @mock.patch("billing.ponts.requests.post", return_value=reponse())
    def test_abonnement_actif_envoie_pro_signe(self, post):
        services.apply_stripe_subscription(stripe_sub(self.user, self.plan))
        post.assert_called_once()
        kwargs = post.call_args.kwargs
        body, headers = kwargs["data"], kwargs["headers"]
        attendu = hmac.new(SECRET.encode(), f"{headers['X-Pont-Horodatage']}.".encode() + body, hashlib.sha256).hexdigest()
        self.assertEqual(headers["X-Pont-Signature"], attendu)
        self.assertLess(abs(int(headers["X-Pont-Horodatage"]) - time.time()), 5)
        donnees = json.loads(body)
        self.assertEqual((donnees["offre"], donnees["email"], donnees["reference"]), ("pro", "ana@x.co", f"user-{self.user.pk}"))
        self.assertTrue(donnees["evenement"] and donnees["etat_le"] and donnees["fin_periode"])
        bridge = YoutubeBridge.objects.get(user=self.user)
        self.assertTrue(bridge.delivered)
        self.assertEqual(bridge.offer, "pro")

    @mock.patch("billing.ponts.requests.post", return_value=reponse())
    def test_annulation_et_impaye_envoient_gratuit(self, post):
        services.apply_stripe_subscription(stripe_sub(self.user, self.plan))
        services.apply_stripe_subscription(stripe_sub(self.user, self.plan, status="canceled"))
        self.assertEqual(json.loads(post.call_args.kwargs["data"])["offre"], "gratuit")
        services.apply_stripe_subscription(stripe_sub(self.user, self.plan, status="active"))
        services.apply_stripe_subscription(stripe_sub(self.user, self.plan, status="unpaid"))
        self.assertEqual(json.loads(post.call_args.kwargs["data"])["offre"], "gratuit")
        self.assertEqual(post.call_count, 4)

    @mock.patch("billing.ponts.requests.post", return_value=reponse())
    def test_autre_produit_aucun_appel(self, post):
        services.apply_stripe_subscription(stripe_sub(self.user, self.autre))
        post.assert_not_called()

    @mock.patch("billing.ponts.requests.post", return_value=reponse())
    def test_meme_etat_pas_renvoye(self, post):
        services.apply_stripe_subscription(stripe_sub(self.user, self.plan))
        services.apply_stripe_subscription(stripe_sub(self.user, self.plan))   # webhook en double / page de succès
        self.assertEqual(post.call_count, 1)

    @mock.patch("billing.ponts.requests.post", return_value=reponse(compte_cree=True, resultat="pro_active"))
    def test_compte_cree_sur_le_service_retenu(self, post):
        services.apply_stripe_subscription(stripe_sub(self.user, self.plan))
        self.assertTrue(YoutubeBridge.objects.get(user=self.user).account_created)

    @override_settings(CELERY_TASK_ALWAYS_EAGER=False)
    @mock.patch("billing.tasks.retry_youtube_bridge.apply_async")
    @mock.patch("billing.ponts.requests.post", side_effect=requests.ConnectionError("panne"))
    def test_echec_nouvel_essai_en_tache_de_fond(self, post, apply_async):
        local = services.apply_stripe_subscription(stripe_sub(self.user, self.plan))
        self.assertTrue(local.is_active)   # le paiement reste valide même si le service est en panne
        bridge = YoutubeBridge.objects.get(user=self.user)
        self.assertFalse(bridge.delivered)
        self.assertIn("injoignable", bridge.last_error)
        apply_async.assert_called_once_with((self.user.pk, 1), countdown=ponts.RETRY_DELAYS[0])

    @override_settings(CELERY_TASK_ALWAYS_EAGER=False)
    @mock.patch("billing.tasks.retry_youtube_bridge.apply_async")
    def test_tache_de_nouvel_essai(self, apply_async):
        Subscription.objects.create(user=self.user, plan=self.plan, status="active")
        with mock.patch("billing.ponts.requests.post", return_value=reponse(status=500)):
            self.assertFalse(tasks.retry_youtube_bridge(self.user.pk, 1))
        apply_async.assert_called_once_with((self.user.pk, 2), countdown=ponts.RETRY_DELAYS[1])
        apply_async.reset_mock()
        with mock.patch("billing.ponts.requests.post", return_value=reponse(status=500)):
            tasks.retry_youtube_bridge(self.user.pk, len(ponts.RETRY_DELAYS))   # dernier essai : on s'arrête
        apply_async.assert_not_called()
        with mock.patch("billing.ponts.requests.post", return_value=reponse()):
            self.assertTrue(tasks.retry_youtube_bridge(self.user.pk, 3))
        self.assertTrue(YoutubeBridge.objects.get(user=self.user).delivered)

    @mock.patch("billing.ponts.requests.post", return_value=reponse())
    def test_rattrapage_quotidien(self, post):
        Subscription.objects.create(user=self.user, plan=self.plan, status="active")
        bob = User.objects.create_user("bob", "bob@x.co", "pw-Solide-123")
        Subscription.objects.create(user=bob, plan=self.plan, status="canceled")
        User.objects.create_user("eve", "eve@x.co", "pw-Solide-123")   # jamais abonnée : rien à envoyer
        out = StringIO()
        call_command("rattrapage_youtube_uploader", stdout=out)
        self.assertIn("2 état(s) envoyé(s)", out.getvalue())
        offres = sorted(json.loads(c.kwargs["data"])["offre"] for c in post.call_args_list)
        self.assertEqual(offres, ["gratuit", "pro"])
        self.assertEqual(tasks.sync_youtube_bridges()["envoyes"], 2)

    @mock.patch("billing.ponts.requests.post", return_value=reponse())
    @mock.patch("billing.services.stripe.Subscription.cancel")
    def test_annulation_immediate_previent_le_service(self, cancel, post):
        sub = Subscription.objects.create(user=self.user, plan=self.plan, status="active", stripe_subscription_id="sub_9")
        services.cancel_subscription(sub, at_period_end=False)
        self.assertEqual(json.loads(post.call_args.kwargs["data"])["offre"], "gratuit")

    @mock.patch("billing.ponts.requests.post", return_value=reponse())
    def test_fin_de_periode_previent_le_service(self, post):
        Subscription.objects.create(user=self.user, plan=self.plan, status="active", cancel_at_period_end=True,
                                    current_period_end=timezone.now() - timedelta(hours=1))
        tasks.expire_ended_subscriptions()
        self.assertEqual(json.loads(post.call_args.kwargs["data"])["offre"], "gratuit")

    @override_settings(PONT_SECRET="")
    @mock.patch("billing.ponts.requests.post")
    def test_sans_secret_aucun_appel(self, post):
        services.apply_stripe_subscription(stripe_sub(self.user, self.plan))
        post.assert_not_called()
        self.assertIn("PONT_SECRET", YoutubeBridge.objects.get(user=self.user).last_error)


@PONT
class PagesTests(Base):
    def test_fiche_produit_beta_et_commencer_gratuitement(self):
        page = self.client.get(reverse("catalog:detail", args=["youtube-uploader"]))
        self.assertContains(page, "Bêta")
        self.assertContains(page, "https://api.batchcodeia.com/inscription/")
        self.assertContains(page, "Passer à Pro")
        self.assertContains(page, "même adresse courriel")

    def test_tarifs_gratuit_et_createur(self):
        page = self.client.get(reverse("solutions:pricing"))
        self.assertContains(page, "Commencer gratuitement")
        self.assertContains(page, "Créateur")

    def test_retour_apres_paiement_acces_pro(self):
        self.client.force_login(self.user)
        sub = Subscription.objects.create(user=self.user, plan=self.plan, status="active")
        YoutubeBridge.objects.create(user=self.user, offer="pro", email="ana@x.co", delivered=True, account_created=True)
        with mock.patch("billing.views.services.sync_subscription_session", return_value=sub):
            page = self.client.get(reverse("billing:subscription_success") + "?session_id=cs_1")
        self.assertContains(page, "Votre accès Pro est actif")
        self.assertContains(page, "https://api.batchcodeia.com/mot-de-passe-oublie/")

    def test_retour_apres_paiement_activation_en_cours(self):
        self.client.force_login(self.user)
        sub = Subscription.objects.create(user=self.user, plan=self.plan, status="active")
        with mock.patch("billing.views.services.sync_subscription_session", return_value=sub):
            page = self.client.get(reverse("billing:subscription_success") + "?session_id=cs_1")
        self.assertContains(page, "est en cours d")
        self.assertContains(page, "même adresse courriel (ana@x.co)")

    def test_retour_autre_abonnement_inchange(self):
        self.client.force_login(self.user)
        sub = Subscription.objects.create(user=self.user, plan=self.autre, status="active")
        with mock.patch("billing.views.services.sync_subscription_session", return_value=sub):
            page = self.client.get(reverse("billing:subscription_success") + "?session_id=cs_1")
        self.assertEqual(page.status_code, 302)

    def test_mes_abonnements_lien_vers_le_service(self):
        self.client.force_login(self.user)
        Subscription.objects.create(user=self.user, plan=self.plan, status="active")
        page = self.client.get(reverse("dashboard:subscriptions"))
        self.assertContains(page, "Relié à votre compte YouTube Uploader")
        self.assertContains(page, "Ouvrir YouTube Uploader")


class MigrationBetaTests(TestCase):
    def test_produit_passe_en_beta_texte_mis_a_jour(self):
        migration = importlib.import_module("catalog.migrations.0002_youtube_uploader_beta")
        produit = Product.objects.create(name="YouTube Uploader", slug="youtube-uploader", status="live",
                                         tagline=migration.ANCIEN_SLOGAN, description="Texte modifié à la main")
        migration.passer_en_beta(django_apps, None)
        produit.refresh_from_db()
        self.assertEqual(produit.status, "beta")
        self.assertEqual(produit.tagline, migration.NOUVEAU_SLOGAN)
        self.assertEqual(produit.description, "Texte modifié à la main")   # un texte modifié est gardé

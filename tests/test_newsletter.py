"""Infolettre : essai, envoi aux abonnés actifs avec lien de désabonnement, pas de doublon, limite par jour, reprise."""
from django.contrib.admin.helpers import ACTION_CHECKBOX_NAME
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User
from pages import newsletter as service
from pages.models import Newsletter, NewsletterDelivery, Subscriber

LISTE = "admin:pages_newsletter_changelist"


@override_settings(NEWSLETTER_SYNC=True, NEWSLETTER_DAILY_LIMIT=3, SITE_URL="https://batchcodeia.com",
                   EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class NewsletterTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser("admin", "admin@exemple.com", "pw-Solide-123")
        self.client.force_login(self.admin)
        for n in range(5):
            Subscriber.objects.create(email=f"abonne{n}@exemple.com")
        Subscriber.objects.create(email="parti@exemple.com", active=False)
        self.lettre = Newsletter.objects.create(subject="Nouvelle formation JavaScript", body="Bonjour,\nelle est en ligne !")

    def action(self, nom, **extra):
        return self.client.post(reverse(LISTE), {"action": nom, ACTION_CHECKBOX_NAME: [self.lettre.pk], **extra}, follow=True)

    def test_test_email_goes_only_to_the_admin(self):
        self.action("envoyer_essai")
        self.assertEqual([m.to for m in mail.outbox], [["admin@exemple.com"]])
        self.assertFalse(NewsletterDelivery.objects.exists())
        self.lettre.refresh_from_db()
        self.assertIsNone(self.lettre.started_at)  # un essai ne compte pas comme un envoi

    def test_sending_asks_for_confirmation_first(self):
        page = self.action("envoyer_aux_abonnes")
        self.assertContains(page, "Oui, envoyer")
        self.assertContains(page, "<strong>5</strong>")  # 5 abonnés actifs, l'abonné désinscrit n'est pas compté
        self.assertEqual(mail.outbox, [])

    def test_sends_within_daily_limit_then_resumes_without_duplicates(self):
        self.action("envoyer_aux_abonnes", confirmer="oui")
        self.assertEqual(len(mail.outbox), 3)  # limite de 3 par 24 heures
        message = mail.outbox[0]
        self.assertEqual(message.subject, "Nouvelle formation JavaScript")
        self.assertIn("elle est en ligne !", message.body)
        self.assertIn("https://batchcodeia.com/infolettre/desinscription/", message.body)
        self.assertIn("List-Unsubscribe", message.extra_headers)
        self.assertNotIn("parti@exemple.com", [m.to[0] for m in mail.outbox])
        self.lettre.refresh_from_db()
        self.assertIsNotNone(self.lettre.started_at)
        self.assertIsNone(self.lettre.finished_at)

        # limite atteinte : rien ne part, un message l'explique
        page = self.action("envoyer_aux_abonnes", confirmer="oui")
        self.assertContains(page, "limite de 3 courriels")
        self.assertEqual(len(mail.outbox), 3)

        # le lendemain : les 2 abonnés restants, sans renvoyer aux 3 premiers
        NewsletterDelivery.objects.update(sent_at=self.lettre.started_at.replace(year=2000))
        self.action("envoyer_aux_abonnes", confirmer="oui")
        destinataires = [m.to[0] for m in mail.outbox]
        self.assertEqual(len(destinataires), 5)
        self.assertEqual(len(set(destinataires)), 5)
        self.lettre.refresh_from_db()
        self.assertIsNotNone(self.lettre.finished_at)
        self.assertContains(self.client.get(reverse(LISTE)), "Envoyée le")

    def test_unsubscribe_link_from_the_email_works(self):
        self.action("envoyer_aux_abonnes", confirmer="oui")
        lien = next(l for l in mail.outbox[0].body.splitlines() if "desinscription" in l).split("https://batchcodeia.com")[1]
        self.client.logout()
        self.client.get(lien)
        self.assertFalse(Subscriber.objects.get(email=mail.outbox[0].to[0]).active)

    def test_sent_newsletter_can_no_longer_be_edited(self):
        self.action("envoyer_aux_abonnes", confirmer="oui")
        page = self.client.get(reverse("admin:pages_newsletter_change", args=[self.lettre.pk]))
        self.assertNotContains(page, 'name="subject"')

    def test_failed_email_is_retried_later(self):
        from unittest import mock
        with mock.patch("django.core.mail.EmailMessage.send", side_effect=OSError("serveur indisponible")):
            self.assertEqual(service.send_batch(self.lettre), 0)
        self.assertFalse(NewsletterDelivery.objects.exists())  # rien n'est noté comme envoyé
        self.assertEqual(service.send_batch(self.lettre), 3)

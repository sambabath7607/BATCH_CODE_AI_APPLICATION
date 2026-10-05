import os
import re

from django.conf import settings
from django.core import mail
from django.test import TestCase
from django.utils import translation

from accounts.models import User
from notifications.i18n import Msg
from notifications.models import Notification
from notifications.services import notify


class _ResetLanguage(TestCase):
    def tearDown(self):  # la langue active est propre au fil d'exécution : on la remet pour les tests suivants
        translation.activate(settings.LANGUAGE_CODE)
        super().tearDown()


class LanguageUrlTests(_ResetLanguage):
    def test_default_is_french_without_prefix(self):
        r = self.client.get("/")
        self.assertContains(r, '<html lang="fr"')

    def test_unprefixed_url_stays_french_whatever_the_browser_says(self):
        r = self.client.get("/", HTTP_ACCEPT_LANGUAGE="en")
        self.assertContains(r, '<html lang="fr"')  # une adresse = une langue (référencement)

    def test_english_prefix(self):
        r = self.client.get("/en/")
        self.assertContains(r, '<html lang="en"')
        self.assertNotContains(r, "Se connecter")
        self.assertContains(r, 'href="/en/formations/"')

    def test_hreflang_and_canonical(self):
        r = self.client.get("/en/formations/")
        base = settings.SITE_URL.rstrip("/")
        self.assertContains(r, f'<link rel="canonical" href="{base}/en/formations/">')
        self.assertContains(r, f'hreflang="fr" href="{base}/formations/"')
        self.assertContains(r, f'hreflang="en" href="{base}/en/formations/"')
        self.assertContains(r, f'hreflang="x-default" href="{base}/formations/"')

    def test_switch_redirects_to_translated_url_and_sets_cookie(self):
        r = self.client.post("/langue/setlang/", {"language": "en", "next": "/formations/"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(r["Location"], "/en/formations/")
        self.assertEqual(self.client.cookies[settings.LANGUAGE_COOKIE_NAME].value, "en")
        back = self.client.post("/langue/setlang/", {"language": "fr", "next": "/en/formations/"})
        self.assertEqual(back["Location"], "/formations/")

    def test_prefixed_visit_sets_cookie_for_ajax(self):
        r = self.client.get("/en/")
        self.assertEqual(r.cookies[settings.LANGUAGE_COOKIE_NAME].value, "en")

    def test_unknown_language_ignored(self):
        self.client.post("/langue/setlang/", {"language": "xx", "next": "/"})
        self.assertNotIn("xx", [c.value for c in self.client.cookies.values()])

    def test_open_redirect_blocked(self):
        r = self.client.post("/langue/setlang/", {"language": "en", "next": "https://evil.example/"})
        self.assertFalse(r["Location"].startswith("https://evil"))

    def test_set_language_requires_post(self):
        self.assertEqual(self.client.get("/langue/setlang/").status_code, 405)

    def test_webhooks_and_oauth_return_stay_unprefixed(self):
        self.assertNotEqual(self.client.post("/paiement/webhook/", b"{}", content_type="application/json").status_code, 404)
        self.assertEqual(self.client.get("/compte/social/google/retour/").status_code, 404)  # fournisseur non configuré

    def test_sitemap_lists_both_languages(self):
        body = self.client.get("/sitemap.xml").content.decode()
        self.assertIn("/en/formations/", body)
        self.assertIn('hreflang="en"', body)

    def test_robots_blocks_private_areas_in_both_languages(self):
        body = self.client.get("/robots.txt").content.decode()
        self.assertIn("Disallow: /compte/", body)
        self.assertIn("Disallow: /en/compte/", body)

    def test_api_follows_accept_language(self):
        r = self.client.get("/api/me/", HTTP_ACCEPT_LANGUAGE="en")
        self.assertEqual(r["Content-Language"], "en")
        self.assertEqual(self.client.get("/api/me/")["Content-Language"], "fr")


class MessageLanguageTests(_ResetLanguage):
    def test_user_language_set_at_creation_from_active_language(self):
        with translation.override("en"):
            u = User.objects.create_user("eng", "e@x.co", "pw-Solide-123")
        self.assertEqual(u.language, "en")
        self.assertEqual(User.objects.create_user("fra", "f@x.co", "pw-Solide-123").language, "fr")

    def test_notification_and_email_use_recipient_language(self):
        with translation.override("en"):
            u = User.objects.create_user("eng", "e@x.co", "pw-Solide-123")
        notify(u, Msg("Commande %(number)s confirmée", number="A1"), Msg("Vos cours sont disponibles dans « Mes cours »."),
               url="/mes-cours/", email=True)
        note = Notification.objects.get(user=u)
        self.assertEqual(note.title, "Order A1 confirmed")
        self.assertIn("My courses", note.body)
        self.assertIn("Order A1 confirmed", mail.outbox[0].subject)

    def test_email_link_is_prefixed_for_english(self):
        with translation.override("en"):
            u = User.objects.create_user("eng", "e@x.co", "pw-Solide-123")
        notify(u, Msg("Commande %(number)s confirmée", number="A1"), url="/mes-cours/", email=True)
        self.assertIn("/en/mes-cours/", mail.outbox[-1].body)
        self.assertEqual(Notification.objects.get(user=u).url, "/mes-cours/")  # l'application mobile lit l'adresse brute

    def test_french_recipient_keeps_french_whatever_the_active_language(self):
        u = User.objects.create_user("fra", "f@x.co", "pw-Solide-123")
        with translation.override("en"):
            notify(u, Msg("Commande %(number)s confirmée", number="A1"))
        self.assertEqual(Notification.objects.get(user=u).title, "Commande A1 confirmée")

    def test_plain_text_is_not_translated(self):
        with translation.override("en"):
            u = User.objects.create_user("eng", "e@x.co", "pw-Solide-123")
        notify(u, "Titre libre", "Message écrit par un utilisateur")
        self.assertEqual(Notification.objects.get(user=u).body, "Message écrit par un utilisateur")

    def test_verification_email_in_user_language(self):
        from accounts import security
        with translation.override("en"):
            u = User.objects.create_user("eng", "e@x.co", "pw-Solide-123")
        security.send_verification_email(u)
        self.assertIn("confirm your email", mail.outbox[-1].subject)

    def test_switching_language_updates_member_language(self):
        u = User.objects.create_user("fra", "f@x.co", "pw-Solide-123")
        self.client.force_login(u)
        self.client.post("/langue/setlang/", {"language": "en", "next": "/"})
        u.refresh_from_db()
        self.assertEqual(u.language, "en")

    def test_push_token_registration_stores_app_language(self):
        u = User.objects.create_user("fra", "f@x.co", "pw-Solide-123")
        self.client.force_login(u)
        r = self.client.post("/api/me/push-token/", {"token": "ExponentPushToken[abcdefghijklmnop]", "platform": "ios"},
                             HTTP_ACCEPT_LANGUAGE="en")
        self.assertEqual(r.status_code, 204)
        u.refresh_from_db()
        self.assertEqual(u.language, "en")


class CatalogTests(TestCase):
    def test_catalog_placeholders_match(self):
        from babel.messages.pofile import read_po
        path = os.path.join(settings.BASE_DIR, "locale", "en", "LC_MESSAGES", "django.po")
        with open(path, "rb") as fh:
            cat = read_po(fh)
        pat = re.compile(r"%\([a-z_0-9]+\)[sdf]|%[sd]")
        for m in cat:
            if m.id and m.string and isinstance(m.id, str):
                self.assertEqual(set(pat.findall(m.id)), set(pat.findall(m.string)), m.id)

    def test_no_missing_python_messages(self):
        import subprocess, sys
        out = subprocess.run([sys.executable, os.path.join(settings.BASE_DIR, "tools", "missing_messages.py")],
                             capture_output=True, text=True, cwd=settings.BASE_DIR)
        self.assertEqual(out.stdout.strip(), "", out.stdout)


class PasswordResetTests(_ResetLanguage):
    def test_pages_use_site_theme_not_admin(self):
        for url in ("/compte/password_reset/", "/en/compte/password_reset/", "/compte/password_reset/done/", "/compte/reset/done/"):
            r = self.client.get(url)
            self.assertContains(r, "site-header", msg_prefix=url)
            self.assertNotContains(r, "Administration de Django", msg_prefix=url)

    def test_reset_email_in_each_language(self):
        User.objects.create_user("fra", "f@x.co", "pw-Solide-123")
        self.client.post("/compte/password_reset/", {"email": "f@x.co"})
        self.assertIn("réinitialisation", mail.outbox[-1].subject)
        self.assertIn("/compte/reset/", mail.outbox[-1].body)
        self.client.post("/en/compte/password_reset/", {"email": "f@x.co"})
        self.assertIn("password reset", mail.outbox[-1].subject)
        self.assertIn("You asked to change your password", mail.outbox[-1].body)
        self.assertIn("/en/compte/reset/", mail.outbox[-1].body)

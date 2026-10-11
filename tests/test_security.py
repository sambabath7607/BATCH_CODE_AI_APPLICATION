import json
import os
import tempfile
import zipfile
from datetime import timedelta
from pathlib import Path

from django.core import mail
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts import security
from accounts.models import LoginFailure, User

from .test_flow import make_course

PW = "pw-Solide-123"
RFC_SECRET = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"  # « 12345678901234567890 » (annexe B du RFC 6238)


class LoginThrottleTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("eleve", "e@x.co", PW)

    def bad(self, name="eleve"):
        return self.client.post(reverse("login"), {"username": name, "password": "faux"})

    def test_lock_after_five_failures_even_with_right_password(self):
        for _ in range(5):
            self.bad()
        r = self.client.post(reverse("login"), {"username": "eleve", "password": PW})
        self.assertContains(r, "Trop de tentatives")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_success_resets_counter(self):
        for _ in range(3):
            self.bad()
        self.client.post(reverse("login"), {"username": "eleve", "password": PW})
        self.assertIn("_auth_user_id", self.client.session)
        self.assertEqual(LoginFailure.objects.filter(key="u:eleve").count(), 0)

    def test_lock_is_per_account(self):
        User.objects.create_user("autre", "a@x.co", PW)
        for _ in range(5):
            self.bad()
        self.client.post(reverse("login"), {"username": "autre", "password": PW})
        self.assertIn("_auth_user_id", self.client.session)

    def test_behind_nginx_each_visitor_has_own_ip(self):
        """Derrière Nginx, 25 échecs d'un visiteur ne bloquent pas la connexion d'un autre visiteur."""
        for i in range(security.MAX_IP_FAILURES):
            self.client.post(reverse("login"), {"username": f"inconnu{i}", "password": "faux"},
                             REMOTE_ADDR="127.0.0.1", HTTP_X_REAL_IP="203.0.113.7")
        self.assertTrue(security.is_locked("eleve", "203.0.113.7"))
        self.client.post(reverse("login"), {"username": "eleve", "password": PW},
                         REMOTE_ADDR="127.0.0.1", HTTP_X_REAL_IP="198.51.100.9")
        self.assertIn("_auth_user_id", self.client.session)

    def test_client_ip_trusts_real_ip_only_from_local_proxy(self):
        def ip(remote, real=None):
            meta = {"REMOTE_ADDR": remote}
            if real is not None:
                meta["HTTP_X_REAL_IP"] = real
            return security.client_ip(type("R", (), {"META": meta})())

        self.assertEqual(ip("127.0.0.1", "203.0.113.7"), "203.0.113.7")    # via Nginx
        self.assertEqual(ip("", "2001:db8::1"), "2001:db8::1")             # via socket Unix
        self.assertEqual(ip("198.51.100.9", "203.0.113.7"), "198.51.100.9")  # en-tête imposé par le visiteur : ignoré
        self.assertEqual(ip("127.0.0.1", "pas-une-ip"), "127.0.0.1")       # en-tête invalide : ignoré
        self.assertEqual(ip("127.0.0.1"), "127.0.0.1")                      # serveur de développement

    def test_admin_login_redirects_to_site_login(self):
        r = self.client.get("/admin/login/")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/compte/login/", r["Location"])


class RateLimitTests(TestCase):
    """Limite des demandes par heure : inscription, mot de passe oublié, contact, infolettre."""

    VIA = {"REMOTE_ADDR": "127.0.0.1", "HTTP_X_REAL_IP": "203.0.113.7"}
    AUTRE = {"REMOTE_ADDR": "127.0.0.1", "HTTP_X_REAL_IP": "198.51.100.9"}

    def signup(self, i, via=VIA):
        data = {"username": f"robot{i}", "email": f"robot{i}@example.com", "password1": "Zx9-secret-pass", "password2": "Zx9-secret-pass"}
        r = self.client.post(reverse("accounts:signup"), data, **via)
        self.client.logout()
        return r

    def test_signup_limited_per_ip(self):
        limit = security.LIMITS["signup"][0]
        for i in range(limit):
            self.assertEqual(self.signup(i).status_code, 302)
        r = self.signup(limit)
        self.assertContains(r, "Trop de demandes")
        self.assertFalse(User.objects.filter(username=f"robot{limit}").exists())
        self.assertEqual(self.signup(99, via=self.AUTRE).status_code, 302)  # une autre adresse n'est pas touchée

    def test_password_reset_limited_per_email(self):
        User.objects.create_user("eleve", "e@x.co", PW)
        limit = security.LIMITS["reset-email"][0]
        for _ in range(limit + 2):
            self.client.post(reverse("password_reset"), {"email": "e@x.co"}, **self.VIA)
        self.assertEqual(len(mail.outbox), limit)  # pas plus de courriels envoyés que la limite

    def test_password_reset_limited_per_ip(self):
        limit = security.LIMITS["reset-ip"][0]
        for i in range(limit):
            self.assertEqual(self.client.post(reverse("password_reset"), {"email": f"x{i}@x.co"}, **self.VIA).status_code, 302)
        r = self.client.post(reverse("password_reset"), {"email": "y@x.co"}, **self.VIA)
        self.assertContains(r, "Trop de demandes")

    def test_contact_and_newsletter_limited(self):
        from pages.models import ContactMessage, Subscriber

        data = {"name": "A", "email": "a@x.co", "subject": "Bonjour", "message": "Un message."}
        for _ in range(security.LIMITS["contact"][0] + 3):
            self.client.post(reverse("pages:contact"), data, **self.VIA)
        self.assertEqual(ContactMessage.objects.count(), security.LIMITS["contact"][0])
        for i in range(security.LIMITS["newsletter"][0] + 3):
            self.client.post(reverse("pages:newsletter"), {"email": f"n{i}@x.co"}, **self.VIA)
        self.assertEqual(Subscriber.objects.count(), security.LIMITS["newsletter"][0])

    def test_counters_expire(self):
        for _ in range(security.LIMITS["contact"][0]):
            security.rate_limited("contact", "203.0.113.7")
        self.assertTrue(security.rate_limited("contact", "203.0.113.7"))
        LoginFailure.objects.update(created_at=timezone.now() - timedelta(hours=2))
        self.assertFalse(security.rate_limited("contact", "203.0.113.7"))


class EmailVerificationTests(TestCase):
    def test_signup_sends_link_and_link_verifies(self):
        self.client.post(reverse("accounts:signup"), {
            "username": "neo", "first_name": "N", "last_name": "O", "email": "neo@x.co", "role": "student",
            "password1": "Tres-Solide-2026!", "password2": "Tres-Solide-2026!",
        })
        user = User.objects.get(username="neo")
        self.assertFalse(user.email_verified)
        self.assertEqual(len(mail.outbox), 1)
        link = [w for w in mail.outbox[0].body.split() if "/compte/verifier/" in w][0]
        self.client.get(link.replace("http://localhost:8000", ""))
        user.refresh_from_db()
        self.assertTrue(user.email_verified)

    def test_bad_and_foreign_tokens_rejected(self):
        u = User.objects.create_user("a", "a@x.co", PW)
        self.client.get(reverse("accounts:verify_email", args=["nimportequoi"]))
        u.refresh_from_db()
        self.assertFalse(u.email_verified)
        tok = security.verification_token(u)
        u.email = "autre@x.co"
        u.save()  # le courriel a changé : l'ancien lien ne vaut plus
        self.client.get(reverse("accounts:verify_email", args=[tok]))
        u.refresh_from_db()
        self.assertFalse(u.email_verified)

    @override_settings(REQUIRE_VERIFIED_EMAIL=True)
    def test_unverified_cannot_buy_or_publish_but_verified_can_start(self):
        teacher = User.objects.create_user("prof", "p@x.co", PW, role="instructor")
        course = make_course(teacher, published=False)[0]
        self.client.login(username="prof", password=PW)
        self.client.post(reverse("courses:course_publish", args=[course.pk]))
        course.refresh_from_db()
        self.assertFalse(course.is_published)
        teacher.email_verified = True
        teacher.save()
        self.client.post(reverse("courses:course_publish", args=[course.pk]))
        course.refresh_from_db()
        self.assertTrue(course.is_published)
        User.objects.create_user("eleve", "e@x.co", PW)
        self.client.login(username="eleve", password=PW)
        self.client.post(reverse("marketplace:buy", args=[course.pk]))
        from marketplace.models import Order
        self.assertEqual(Order.objects.count(), 0)


class TotpTests(TestCase):
    def test_rfc6238_vector(self):
        self.assertEqual(security._hotp(RFC_SECRET, 59 // 30), "287082")
        self.assertEqual(security.totp_counter_match(RFC_SECRET, "287082", now=59), 1)
        self.assertIsNone(security.totp_counter_match(RFC_SECRET, "000000", now=59))
        self.assertIsNone(security.totp_counter_match(RFC_SECRET, "abc", now=59))

    def test_code_cannot_be_replayed(self):
        u = User.objects.create_user("a", "a@x.co", PW, totp_secret=RFC_SECRET, totp_enabled=True)
        self.assertTrue(security.verify_totp(u, "287082", now=59))
        self.assertFalse(security.verify_totp(u, "287082", now=59))

    def _code(self, secret):
        import time
        return security._hotp(secret, int(time.time() // 30))

    def test_setup_then_login_requires_code(self):
        u = User.objects.create_user("eleve", "e@x.co", PW)
        self.client.login(username="eleve", password=PW)
        r = self.client.get(reverse("accounts:two_factor_setup"))
        self.assertContains(r, "Confirmer")
        secret = self.client.session["totp_setup_secret"]
        bad = self.client.post(reverse("accounts:two_factor_setup"), {"code": "000000"})
        self.assertContains(bad, "Code incorrect")
        self.client.post(reverse("accounts:two_factor_setup"), {"code": self._code(secret)})
        u.refresh_from_db()
        self.assertTrue(u.totp_enabled)
        # nouvelle connexion : le mot de passe seul ne suffit plus
        self.client.logout()
        r = self.client.post(reverse("login"), {"username": "eleve", "password": PW})
        self.assertRedirects(r, reverse("accounts:two_factor"), fetch_redirect_response=False)
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertEqual(self.client.get(reverse("accounts:dashboard")).status_code, 302)
        wrong = self.client.post(reverse("accounts:two_factor"), {"code": "123456"})
        self.assertContains(wrong, "invalide")
        u.totp_last_counter = 0
        u.save()
        ok = self.client.post(reverse("accounts:two_factor"), {"code": self._code(secret)})
        self.assertEqual(ok.status_code, 302)
        self.assertIn("_auth_user_id", self.client.session)

    def test_two_factor_page_without_pending_login_redirects(self):
        self.assertRedirects(self.client.get(reverse("accounts:two_factor")), reverse("login"), fetch_redirect_response=False)

    def test_disable_needs_password_and_code(self):
        import time
        u = User.objects.create_user("eleve", "e@x.co", PW, totp_secret=RFC_SECRET, totp_enabled=True)
        self.client.force_login(u)
        self.client.post(reverse("accounts:security"), {"password": "faux", "code": "000000"})
        u.refresh_from_db()
        self.assertTrue(u.totp_enabled)
        code = security._hotp(RFC_SECRET, int(time.time() // 30))
        self.client.post(reverse("accounts:security"), {"password": PW, "code": code})
        u.refresh_from_db()
        self.assertFalse(u.totp_enabled)


class DataPrivacyTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user("prof", "p@x.co", PW, role="instructor")
        self.student = User.objects.create_user("eleve", "e@x.co", PW, first_name="Ève")
        self.course = make_course(self.teacher)[0]
        from marketplace.services import create_order, fulfill_order
        fulfill_order(create_order(self.student, [self.course]))
        self.client.login(username="eleve", password=PW)

    def test_export_contains_own_data_only(self):
        r = self.client.get(reverse("accounts:export_data"))
        data = json.loads(r.content)
        self.assertEqual(data["compte"]["courriel"], "e@x.co")
        self.assertEqual(data["commandes"][0]["cours"], ["Python pour débutants"])
        self.assertNotIn("p@x.co", r.content.decode())

    def test_export_requires_login(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("accounts:export_data")).status_code, 302)

    def test_delete_needs_password_then_anonymizes_and_keeps_orders(self):
        self.client.post(reverse("accounts:delete_account"), {"password": "faux"})
        self.student.refresh_from_db()
        self.assertTrue(self.student.is_active)
        self.client.post(reverse("accounts:delete_account"), {"password": PW})
        self.student.refresh_from_db()
        self.assertFalse(self.student.is_active)
        self.assertEqual(self.student.email, f"supprime-{self.student.pk}@invalid.local")
        self.assertEqual(self.student.first_name, "")
        self.assertFalse(self.student.has_usable_password())
        self.assertEqual(self.student.orders.count(), 1)  # facture conservée
        self.assertFalse(self.client.login(username="eleve", password=PW))

    def test_instructor_with_published_course_cannot_delete(self):
        self.client.login(username="prof", password=PW)
        self.client.post(reverse("accounts:delete_account"), {"password": PW})
        self.teacher.refresh_from_db()
        self.assertTrue(self.teacher.is_active)


class BackupTests(TestCase):
    def test_backup_zip_contains_data_and_media(self):
        User.objects.create_user("eleve", "e@x.co", PW)
        with tempfile.TemporaryDirectory() as media, tempfile.TemporaryDirectory() as dest:
            (Path(media) / "lessons").mkdir()
            (Path(media) / "lessons" / "a.pdf").write_bytes(b"%PDF-1")
            with override_settings(MEDIA_ROOT=media):
                call_command("backup_site", dir=dest, stdout=open(os.devnull, "w"))
            zips = list(Path(dest).glob("sauvegarde-*.zip"))
            self.assertEqual(len(zips), 1)
            with zipfile.ZipFile(zips[0]) as z:
                names = z.namelist()
                self.assertIn("donnees.json", names)
                self.assertIn("media/lessons/a.pdf", names)
                self.assertIn("eleve", z.read("donnees.json").decode())

from unittest import mock

from django.test import TestCase, override_settings
from django.urls import reverse

from accounts import oauth
from accounts.models import SocialAccount, User

PW = "pw-Solide-123"
CONF = override_settings(GOOGLE_CLIENT_ID="gid", GOOGLE_CLIENT_SECRET="gsec", GITHUB_CLIENT_ID="", GITHUB_CLIENT_SECRET="",
                         SITE_URL="https://site.test")


def profile(email="neuf@x.co", uid="g1", name="Neuf Membre"):
    return {"uid": uid, "email": email, "name": name}


@CONF
class FlowTests(TestCase):
    def begin(self):
        r = self.client.get(reverse("accounts:social_start", args=["google"]))
        self.assertEqual(r.status_code, 302)
        return self.client.session["oauth"]["state"], r["Location"]

    def callback(self, state, prof, code="abc"):
        with mock.patch("accounts.oauth.fetch_profile", return_value=prof):
            return self.client.get(reverse("accounts:social_callback", args=["google"]), {"state": state, "code": code})

    def test_only_configured_providers(self):
        self.assertEqual(self.client.get(reverse("accounts:social_start", args=["github"])).status_code, 404)
        self.assertEqual(self.client.get(reverse("accounts:social_start", args=["nope"])).status_code, 404)

    def test_authorize_url_has_state_and_pkce(self):
        state, url = self.begin()
        self.assertIn(f"state={state}", url)
        self.assertIn("code_challenge_method=S256", url)
        self.assertIn("redirect_uri=https%3A%2F%2Fsite.test%2Fcompte%2Fsocial%2Fgoogle%2Fretour%2F", url)

    def test_new_user_created_as_student_verified(self):
        state, _ = self.begin()
        r = self.callback(state, profile())
        self.assertEqual(r.status_code, 302)
        user = User.objects.get(email="neuf@x.co")
        self.assertEqual((user.role, user.email_verified, user.has_usable_password()), ("student", True, False))
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_bad_state_rejected(self):
        self.begin()
        r = self.callback("faux", profile())
        self.assertRedirects(r, reverse("login"), fetch_redirect_response=False)
        self.assertFalse(User.objects.filter(email="neuf@x.co").exists())

    def test_state_is_single_use(self):
        state, _ = self.begin()
        self.callback(state, profile())
        self.client.logout()
        r = self.callback(state, profile())
        self.assertRedirects(r, reverse("login"), fetch_redirect_response=False)

    def test_existing_email_is_not_auto_linked(self):
        existing = User.objects.create_user("vieux", "neuf@x.co", PW)
        state, _ = self.begin()
        self.callback(state, profile())
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertFalse(SocialAccount.objects.filter(user=existing).exists())

    def test_returning_user_logs_in_and_2fa_still_required(self):
        user = User.objects.create_user("lie", "lie@x.co", PW)
        SocialAccount.objects.create(user=user, provider="google", uid="g9", email="lie@x.co")
        user.totp_enabled = True
        user.save()
        state, _ = self.begin()
        r = self.callback(state, profile(email="lie@x.co", uid="g9"))
        self.assertRedirects(r, reverse("accounts:two_factor"), fetch_redirect_response=False)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_link_from_security_page_and_unlink_guard(self):
        user = User.objects.create_user("moi", "moi@x.co", PW)
        self.client.login(username="moi", password=PW)
        state, _ = self.begin()
        self.callback(state, profile(email="autre@x.co", uid="g5"))
        self.assertTrue(SocialAccount.objects.filter(user=user, uid="g5").exists())
        self.client.post(reverse("accounts:social_unlink", args=["google"]))
        self.assertFalse(SocialAccount.objects.filter(user=user).exists())

    def test_cannot_unlink_only_login_method(self):
        state, _ = self.begin()
        self.callback(state, profile())
        self.client.post(reverse("accounts:social_unlink", args=["google"]))
        self.assertEqual(SocialAccount.objects.count(), 1)

    def test_login_page_shows_button(self):
        self.assertContains(self.client.get(reverse("login")), "Continuer avec Google")


class ProfileTests(TestCase):
    def fake(self, userinfo, emails=None):
        responses = [mock.Mock(json=lambda: {"access_token": "t"})]
        return responses

    @CONF
    def test_unverified_google_email_rejected(self):
        with mock.patch("accounts.oauth.requests.post", return_value=mock.Mock(json=lambda: {"access_token": "t"})), \
             mock.patch("accounts.oauth.requests.get", return_value=mock.Mock(json=lambda: {"sub": "1", "email": "a@x.co", "email_verified": False})):
            with self.assertRaises(oauth.OAuthError):
                oauth.fetch_profile("google", "code", "ver")

    @override_settings(GITHUB_CLIENT_ID="i", GITHUB_CLIENT_SECRET="s")
    def test_github_uses_primary_verified_email(self):
        def get(url, **kw):
            if url.endswith("/user/emails"):
                return mock.Mock(json=lambda: [{"email": "x@x.co", "primary": False, "verified": True},
                                               {"email": "p@x.co", "primary": True, "verified": True}])
            return mock.Mock(json=lambda: {"id": 7, "login": "octo"})
        with mock.patch("accounts.oauth.requests.post", return_value=mock.Mock(json=lambda: {"access_token": "t"})), \
             mock.patch("accounts.oauth.requests.get", side_effect=get):
            self.assertEqual(oauth.fetch_profile("github", "c", "v"), {"uid": "7", "email": "p@x.co", "name": "octo"})

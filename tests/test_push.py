from unittest import mock

from django.test import TestCase, override_settings

from accounts.models import User
from notifications.models import PushToken
from notifications.services import notify

PW = "pw-Solide-123"
TOKEN = "ExponentPushToken[abcdefghijklmnop]"


class PushTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("eleve", "e@x.co", PW)

    def test_register_validates_token_and_is_per_user(self):
        self.client.login(username="eleve", password=PW)
        self.assertEqual(self.client.post("/api/me/push-token/", {"token": "n'importe quoi"}, content_type="application/json").status_code, 400)
        r = self.client.post("/api/me/push-token/", {"token": TOKEN, "platform": "ios"}, content_type="application/json")
        self.assertEqual(r.status_code, 204)
        other = User.objects.create_user("autre", "a@x.co", PW)
        self.client.login(username="autre", password=PW)
        self.client.post("/api/me/push-token/", {"token": TOKEN}, content_type="application/json")
        self.assertEqual(PushToken.objects.get(token=TOKEN).user, other)  # l'appareil change de propriétaire
        self.client.delete("/api/me/push-token/", {"token": TOKEN}, content_type="application/json")
        self.assertFalse(PushToken.objects.exists())

    def test_notify_sends_push_with_url(self):
        PushToken.objects.create(user=self.user, token=TOKEN)
        with mock.patch("notifications.push.requests.post") as post:
            post.return_value = mock.Mock(json=lambda: {"data": [{"status": "ok"}]})
            notify(self.user, "Nouveau message", "Bonjour", url="/messages/3/")
        sent = post.call_args.kwargs["json"][0]
        self.assertEqual((sent["to"], sent["title"], sent["data"]["url"]), (TOKEN, "Nouveau message", "/messages/3/"))

    def test_dead_device_token_is_removed(self):
        PushToken.objects.create(user=self.user, token=TOKEN)
        with mock.patch("notifications.push.requests.post") as post:
            post.return_value = mock.Mock(json=lambda: {"data": [{"status": "error", "details": {"error": "DeviceNotRegistered"}}]})
            notify(self.user, "x")
        self.assertFalse(PushToken.objects.exists())

    def test_expo_outage_never_breaks_notify(self):
        import requests
        PushToken.objects.create(user=self.user, token=TOKEN)
        with mock.patch("notifications.push.requests.post", side_effect=requests.ConnectionError):
            note = notify(self.user, "x")
        self.assertTrue(note.pk)

    @override_settings(PUSH_ENABLED=False)
    def test_can_be_disabled(self):
        PushToken.objects.create(user=self.user, token=TOKEN)
        with mock.patch("notifications.push.requests.post") as post:
            notify(self.user, "x")
        post.assert_not_called()

    def test_notifications_api(self):
        notify(self.user, "Titre", "Corps", url="/x/")
        self.client.login(username="eleve", password=PW)
        self.assertEqual(self.client.get("/api/notifications/").json()[0]["title"], "Titre")
        self.client.post("/api/notifications/")
        self.assertTrue(self.client.get("/api/notifications/").json()[0]["is_read"])


class AnonymousAccessTests(TestCase):
    def test_new_endpoints_refuse_anonymous(self):
        for method, url in [("get", "/api/conversations/"), ("get", "/api/conversations/1/messages/"),
                            ("post", "/api/conversations/1/messages/"), ("post", "/api/courses/1/conversation/"),
                            ("get", "/api/live/"), ("post", "/api/live/1/book/"), ("delete", "/api/live/1/book/"),
                            ("post", "/api/me/push-token/"), ("delete", "/api/me/push-token/"),
                            ("get", "/api/notifications/"), ("post", "/api/notifications/")]:
            r = getattr(self.client, method)(url)
            self.assertIn(r.status_code, (401, 403), f"{method.upper()} {url} → {r.status_code}")

import base64
import hashlib
import hmac
import json
import time

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User
from courses import video
from courses.forms import LessonForm
from courses.models import Course, Lesson, Module
from learning.models import Enrollment

PW = "pw-Solide-123"
MP4 = b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 8 + bytes(range(256)) * 8  # 2064 octets


def _key_b64():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    return base64.b64encode(pem).decode(), key.public_key()


MUX = dict(MUX_TOKEN_ID="id", MUX_TOKEN_SECRET="sec", MUX_WEBHOOK_SECRET="whs", MUX_SIGNING_KEY_ID="kid")


class Base(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user("prof", "p@x.co", PW, role="instructor")
        self.eleve = User.objects.create_user("eleve", "e@x.co", PW)
        self.autre = User.objects.create_user("autre", "a@x.co", PW)
        self.course = Course.objects.create(instructor=self.teacher, title="Django", price="50", is_published=True)
        module = Module.objects.create(course=self.course, title="M", order=1)
        self.lesson = Lesson.objects.create(
            module=module, title="Vidéo", kind="video", order=1,
            video_file=SimpleUploadedFile("cours.mp4", MP4, "video/mp4"),
            captions_file=SimpleUploadedFile("cours.vtt", b"WEBVTT\n\n00:00.000 --> 00:02.000\nBonjour\n", "text/vtt"),
        )
        Enrollment.objects.create(user=self.eleve, course=self.course, teacher=self.teacher)


class ValidationTests(TestCase):
    def test_accepts_real_mp4_rejects_fake(self):
        video.validate_video(SimpleUploadedFile("a.mp4", MP4))
        with self.assertRaises(Exception):
            video.validate_video(SimpleUploadedFile("a.mp4", b"MZ" + b"\x00" * 100))  # exécutable déguisé
        with self.assertRaises(Exception):
            video.validate_video(SimpleUploadedFile("a.exe", MP4))

    @override_settings(VIDEO_MAX_MB=0)
    def test_size_limit(self):
        with self.assertRaises(Exception):
            video.validate_video(SimpleUploadedFile("a.mp4", MP4))

    def test_captions_must_be_webvtt(self):
        video.validate_captions(SimpleUploadedFile("a.vtt", b"WEBVTT\n"))
        with self.assertRaises(Exception):
            video.validate_captions(SimpleUploadedFile("a.vtt", b"<html>"))

    def test_video_lesson_needs_a_source(self):
        teacher = User.objects.create_user("t", "t@x.co", PW, role="instructor")
        course = Course.objects.create(instructor=teacher, title="X", price="0")
        module = Module.objects.create(course=course, title="M", order=1)
        form = LessonForm({"module": module.pk, "title": "V", "kind": "video", "order": 1}, course=course)
        self.assertFalse(form.is_valid())
        self.assertIn("video_url", form.errors)


class StreamingTests(Base):
    def url(self):
        return reverse("learning:lesson_video", args=[self.lesson.pk])

    def test_protected_from_strangers_and_anonymous(self):
        self.assertEqual(self.client.get(self.url()).status_code, 404)
        self.client.login(username="autre", password=PW)
        self.assertEqual(self.client.get(self.url()).status_code, 404)
        self.assertEqual(self.client.get(reverse("learning:lesson_captions", args=[self.lesson.pk])).status_code, 404)

    def test_student_streams_full_and_partial(self):
        self.client.login(username="eleve", password=PW)
        full = self.client.get(self.url())
        self.assertEqual((full.status_code, full["Accept-Ranges"]), (200, "bytes"))
        self.assertEqual(b"".join(full.streaming_content), MP4)
        part = self.client.get(self.url(), HTTP_RANGE="bytes=100-199")
        self.assertEqual((part.status_code, part["Content-Range"]), (206, f"bytes 100-199/{len(MP4)}"))
        self.assertEqual(b"".join(part.streaming_content), MP4[100:200])
        suffix = self.client.get(self.url(), HTTP_RANGE="bytes=-10")
        self.assertEqual(b"".join(suffix.streaming_content), MP4[-10:])
        self.assertEqual(self.client.get(self.url(), HTTP_RANGE="bytes=99999-").status_code, 416)

    def test_lesson_page_has_player_with_captions(self):
        self.client.login(username="eleve", password=PW)
        page = self.client.get(self.lesson.get_absolute_url())
        self.assertContains(page, "<video")
        self.assertContains(page, "sous-titres.vtt")

    def test_mobile_token_works_only_for_that_lesson(self):
        token = video.stream_token(self.eleve, self.lesson)
        self.assertEqual(self.client.get(f"{self.url()}?t={token}").status_code, 200)
        other = Lesson.objects.create(module=self.lesson.module, title="Autre", kind="video", order=2,
                                      video_file=SimpleUploadedFile("b.mp4", MP4))
        self.assertEqual(self.client.get(reverse("learning:lesson_video", args=[other.pk]) + f"?t={token}").status_code, 404)
        self.assertEqual(self.client.get(f"{self.url()}?t=faux").status_code, 404)
        Enrollment.objects.all().delete()  # accès retiré : le jeton ne suffit plus
        self.assertEqual(self.client.get(f"{self.url()}?t={token}").status_code, 404)

    def test_api_exposes_tokenised_video(self):
        self.client.login(username="eleve", password=PW)
        data = self.client.get(f"/api/lessons/{self.lesson.pk}/").json()["video"]
        self.assertEqual(data["type"], "file")
        self.assertIn("?t=", data["url"])
        self.assertIn("captions_url", data)


class MuxTests(Base):
    def sign(self, body, secret="whs", ts=None):
        ts = str(ts or int(time.time()))
        return f"t={ts},v1=" + hmac.new(secret.encode(), f"{ts}.".encode() + body, hashlib.sha256).hexdigest()

    def event(self, kind="video.asset.ready"):
        return json.dumps({"type": kind, "data": {"id": "asset1", "passthrough": str(self.lesson.pk),
                                                  "playback_ids": [{"id": "pb1", "policy": "signed"}]}}).encode()

    def test_webhook_signature_checked(self):
        key, _ = _key_b64()
        with override_settings(MUX_SIGNING_PRIVATE_KEY=key, **MUX):
            body = self.event()
            url = reverse("courses:mux_webhook")
            self.assertEqual(self.client.post(url, body, content_type="application/json", HTTP_MUX_SIGNATURE="t=1,v1=00").status_code, 400)
            old = self.sign(body, ts=int(time.time()) - 3600)
            self.assertEqual(self.client.post(url, body, content_type="application/json", HTTP_MUX_SIGNATURE=old).status_code, 400)
            self.assertEqual(self.client.post(url, body, content_type="application/json", HTTP_MUX_SIGNATURE=self.sign(body)).status_code, 200)
        self.lesson.refresh_from_db()
        self.assertEqual((self.lesson.mux_status, self.lesson.mux_playback_id), ("ready", "pb1"))

    def test_webhook_off_without_config(self):
        self.assertEqual(self.client.post(reverse("courses:mux_webhook"), b"{}", content_type="application/json").status_code, 503)

    def test_signed_token_is_valid_rs256(self):
        import jwt

        key, public = _key_b64()
        with override_settings(MUX_SIGNING_PRIVATE_KEY=key, **MUX):
            token = video.signed_playback_token("pb1")
        claims = jwt.decode(token, public, algorithms=["RS256"], audience="v")
        self.assertEqual(claims["sub"], "pb1")
        self.assertEqual(jwt.get_unverified_header(token)["kid"], "kid")

    def test_ready_mux_video_uses_player_and_api_stream(self):
        key, _ = _key_b64()
        Lesson.objects.filter(pk=self.lesson.pk).update(mux_status="ready", mux_playback_id="pb1")
        self.client.login(username="eleve", password=PW)
        with override_settings(MUX_SIGNING_PRIVATE_KEY=key, **MUX):
            self.assertContains(self.client.get(self.lesson.get_absolute_url()), "<mux-player")
            self.assertEqual(self.client.get(f"/api/lessons/{self.lesson.pk}/").json()["video"]["type"], "mux")

    def test_only_owner_can_request_upload_and_needs_config(self):
        url = reverse("courses:lesson_mux_upload", args=[self.lesson.pk])
        self.client.login(username="prof", password=PW)
        self.assertEqual(self.client.post(url).status_code, 400)  # Mux non configuré
        User.objects.create_user("p2", "p2@x.co", PW, role="instructor")
        self.client.login(username="p2", password=PW)
        self.assertIn(self.client.post(url).status_code, (403, 404))

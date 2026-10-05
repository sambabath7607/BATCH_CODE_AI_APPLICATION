from unittest import mock

from django.test import TestCase, override_settings
from django.urls import reverse

from courses import transcribe
from courses.models import Lesson

from .test_video import MUX, Base

VTT = "WEBVTT\n\n1\n00:00:00.000 --> 00:00:02.000\nBonjour <i>à tous</i>\n\n2\n00:00:02.000 --> 00:00:04.000\nBonjour <i>à tous</i>\n\n3\n00:00:04.000 --> 00:00:06.000\nOn commence.\n"


class VttTextTests(TestCase):
    def test_strips_header_ids_timing_tags_and_repeats(self):
        self.assertEqual(transcribe.vtt_to_text(VTT), "Bonjour à tous\nOn commence.")

    def test_notes_and_empty(self):
        self.assertEqual(transcribe.vtt_to_text("WEBVTT\n\nNOTE un commentaire\n\n00:01.000 --> 00:02.000\nSalut\n"), "Salut")
        self.assertEqual(transcribe.vtt_to_text("WEBVTT\n"), "")


class Resp:
    def __init__(self, text, ok=True):
        self.text, self.ok = text, ok

    def raise_for_status(self):
        if not self.ok:
            import requests
            raise requests.HTTPError("boom")


@override_settings(TRANSCRIBE_API_KEY="k", TRANSCRIBE_API_URL="https://stt.example/v1")
class AutoCaptionTests(Base):
    def url(self):
        return reverse("courses:lesson_auto_captions", args=[self.lesson.pk])

    def test_generates_captions_from_service(self):
        self.client.force_login(self.teacher)
        with mock.patch("courses.transcribe.requests.post", return_value=Resp(VTT)) as post:
            r = self.client.post(self.url())
        self.assertEqual(r.status_code, 302)
        call = post.call_args
        self.assertEqual(call.args[0], "https://stt.example/v1/audio/transcriptions")
        self.assertEqual(call.kwargs["headers"]["Authorization"], "Bearer k")
        self.assertEqual(call.kwargs["data"]["response_format"], "vtt")
        self.assertEqual(call.kwargs["data"]["language"], "fr")
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.transcript_status, "ready")
        self.assertEqual(self.lesson.transcript, "Bonjour à tous\nOn commence.")
        # la transcription apparaît sous la vidéo pour l'étudiant inscrit
        self.client.force_login(self.eleve)
        page = self.client.get(self.lesson.get_absolute_url())
        self.assertContains(page, "On commence.")
        self.assertContains(page, "Transcription")

    def test_service_failure_marks_failed_and_keeps_old_captions(self):
        self.client.force_login(self.teacher)
        before = self.lesson.transcript
        with mock.patch("courses.transcribe.requests.post", return_value=Resp("", ok=False)):
            self.client.post(self.url())
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.transcript_status, "failed")
        self.assertEqual(self.lesson.transcript, before)

    def test_bad_service_answer_rejected(self):
        self.client.force_login(self.teacher)
        with mock.patch("courses.transcribe.requests.post", return_value=Resp("<html>erreur</html>")):
            self.client.post(self.url())
        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.transcript_status, "failed")

    def test_only_course_owner(self):
        self.client.force_login(self.eleve)
        with mock.patch("courses.transcribe.requests.post") as post:
            r = self.client.post(self.url())
        self.assertEqual(r.status_code, 403)
        post.assert_not_called()

    def test_requires_post_and_login(self):
        self.client.force_login(self.teacher)
        self.assertEqual(self.client.get(self.url()).status_code, 405)
        self.client.logout()
        self.assertEqual(self.client.post(self.url()).status_code, 302)

    def test_api_exposes_transcript_to_enrolled_student(self):
        from api.models import ApiToken
        with mock.patch("courses.transcribe.requests.post", return_value=Resp(VTT)):
            transcribe.run(self.lesson.pk)
        key = ApiToken.issue(self.eleve)
        r = self.client.get(reverse("api-lesson", args=[self.lesson.pk]), HTTP_AUTHORIZATION=f"Bearer {key}")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["video"]["transcript"], "Bonjour à tous\nOn commence.")


@override_settings(TRANSCRIBE_API_KEY="")
class DisabledTests(Base):
    def test_not_configured_message_and_no_button(self):
        self.client.force_login(self.teacher)
        with mock.patch("courses.transcribe.requests.post") as post:
            self.client.post(reverse("courses:lesson_auto_captions", args=[self.lesson.pk]))
        post.assert_not_called()
        page = self.client.get(reverse("courses:lesson_edit", args=[self.lesson.pk]))
        self.assertNotContains(page, "Sous-titres automatiques")

    @override_settings(TRANSCRIBE_API_KEY="k")
    def test_button_shown_when_configured(self):
        self.client.force_login(self.teacher)
        self.assertContains(self.client.get(reverse("courses:lesson_edit", args=[self.lesson.pk])), "Sous-titres automatiques")

    @override_settings(TRANSCRIBE_API_KEY="k")
    def test_link_lessons_refused(self):
        lesson = Lesson.objects.create(module=self.lesson.module, title="Lien", kind="video", order=2, video_url="https://youtu.be/abc")
        self.client.force_login(self.teacher)
        with mock.patch("courses.transcribe.requests.post") as post:
            self.client.post(reverse("courses:lesson_auto_captions", args=[lesson.pk]))
        post.assert_not_called()


@override_settings(**MUX)
class MuxAutoCaptionTests(Base):
    def _upload(self, **post):
        self.lesson.kind = "video"
        self.client.force_login(self.teacher)
        resp = mock.Mock()
        resp.json.return_value = {"data": {"url": "https://storage.example/up"}}
        with mock.patch("courses.video.requests.post", return_value=resp) as p:
            r = self.client.post(reverse("courses:lesson_mux_upload", args=[self.lesson.pk]), post)
        return r, p

    @override_settings(MUX_SIGNING_PRIVATE_KEY="x")
    def test_generated_subtitles_requested(self):
        r, p = self._upload(auto_captions="1")
        self.assertEqual(r.status_code, 200)
        sent = p.call_args.kwargs["json"]["new_asset_settings"]
        self.assertEqual(sent["input"][0]["generated_subtitles"][0]["language_code"], "fr")

    @override_settings(MUX_SIGNING_PRIVATE_KEY="x")
    def test_not_requested_by_default(self):
        r, p = self._upload()
        self.assertNotIn("input", p.call_args.kwargs["json"]["new_asset_settings"])

    @override_settings(MUX_SIGNING_PRIVATE_KEY="x")
    def test_unsupported_language_refused(self):
        Lesson.objects.filter(pk=self.lesson.pk).update(captions_lang="ja")
        r, p = self._upload(auto_captions="1")
        self.assertEqual(r.status_code, 400)
        p.assert_not_called()

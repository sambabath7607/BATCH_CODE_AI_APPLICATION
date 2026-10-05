from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone

from live import ics, services
from live.models import LiveSession

from .test_live import Base

MP4 = b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 64


class IcsTests(Base):
    def test_ics_for_participants_only(self):
        s = self.session(title="Classe; avec, virgule")
        services.book(self.a, s)
        url = reverse("live:session_ics", args=[s.pk])
        self.client.force_login(self.a)
        r = self.client.get(url)
        self.assertEqual(r["Content-Type"], "text/calendar; charset=utf-8")
        body = r.content.decode()
        self.assertTrue(body.startswith("BEGIN:VCALENDAR\r\n"))
        self.assertIn("SUMMARY:Classe" + chr(92) + "; avec" + chr(92) + ", virgule", body)
        self.assertIn("DTSTART:", body)
        self.assertIn("TRIGGER:-PT15M", body)
        self.client.force_login(self.b)  # inscrit à la formation mais pas à la séance
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get(url).status_code, 302)  # connexion exigée

    def test_long_lines_are_folded_and_text_escaped(self):
        s = self.session(title="é" * 80, description="ligne 1\nligne 2")
        body = ics.calendar([s])
        for line in body.split("\r\n"):
            self.assertLessEqual(len(line.encode("utf8")), 75)
        self.assertIn("\\n", body)
        self.assertNotIn("\nligne 2", body.replace("\r\n", "\n").replace("\\n", ""))

    def test_cancelled_session_marked_cancelled(self):
        s = self.session()
        s.cancelled = True
        self.assertIn("STATUS:CANCELLED", ics.calendar([s]))

    def test_add_links(self):
        links = ics.add_links(self.session(title="Mon cours"))
        self.assertTrue(links["google"].startswith("https://calendar.google.com/calendar/render?action=TEMPLATE"))
        self.assertIn("Mon%20cours", links["google"])
        self.assertTrue(links["outlook"].startswith("https://outlook.live.com/"))

    def test_feed_contains_my_sessions_only_and_rejects_bad_token(self):
        mine, other = self.session(title="Pour moi"), self.session(title="Pour les autres")
        services.book(self.a, mine)
        token = ics.feed_token(self.a)
        r = self.client.get(reverse("live:calendar_feed", args=[token]))
        body = r.content.decode()
        self.assertIn("Pour moi", body)
        self.assertNotIn("Pour les autres", body)
        self.assertEqual(self.client.get(reverse("live:calendar_feed", args=["jeton-bidon"])).status_code, 404)
        # le professeur voit les séances qu'il donne
        teacher_body = self.client.get(reverse("live:calendar_feed", args=[ics.feed_token(self.prof)])).content.decode()
        self.assertIn("Pour les autres", teacher_body)
        self.assertIn("Pour moi", teacher_body)
        del other

    def test_schedule_page_shows_links(self):
        s = self.session()
        services.book(self.a, s)
        self.client.force_login(self.a)
        r = self.client.get(reverse("live:schedule"))
        self.assertContains(r, ".ics")
        self.assertContains(r, "calendar.google.com")
        self.assertContains(r, "/seances/calendrier/")


class RecordingTests(Base):
    def test_teacher_adds_file_and_attendees_are_notified_and_can_watch(self):
        s = self.session()
        services.book(self.a, s)
        LiveSession.objects.filter(pk=s.pk).update(starts_at=timezone.now() - timedelta(hours=3))
        self.client.force_login(self.prof)
        r = self.client.post(reverse("live:recording_save", args=[s.pk]),
                             {"recording": SimpleUploadedFile("cours.mp4", MP4, content_type="video/mp4")})
        self.assertEqual(r.status_code, 302)
        s.refresh_from_db()
        self.assertTrue(s.recording_file)
        self.assertTrue(self.a.notifications.filter(title__startswith="Enregistrement disponible").exists())
        self.assertFalse(self.b.notifications.filter(title__startswith="Enregistrement disponible").exists())
        self.client.force_login(self.a)
        video = self.client.get(reverse("live:recording_video", args=[s.pk]), HTTP_RANGE="bytes=0-9")
        self.assertEqual(video.status_code, 206)
        self.assertEqual(b"".join(video.streaming_content), MP4[:10])
        self.assertContains(self.client.get(reverse("live:room", args=[s.pk])), "<video")
        self.assertContains(self.client.get(reverse("live:schedule")), s.title)

    def test_non_attendee_and_anonymous_cannot_watch(self):
        s = self.session()
        services.book(self.a, s)
        LiveSession.objects.filter(pk=s.pk).update(starts_at=timezone.now() - timedelta(hours=3))
        s.refresh_from_db()
        services.set_recording(self.prof, s, SimpleUploadedFile("c.mp4", MP4))
        self.client.force_login(self.b)
        self.assertEqual(self.client.get(reverse("live:recording_video", args=[s.pk])).status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get(reverse("live:recording_video", args=[s.pk])).status_code, 302)

    def test_only_session_teacher_can_add_or_remove(self):
        s = self.session()
        LiveSession.objects.filter(pk=s.pk).update(starts_at=timezone.now() - timedelta(hours=3))
        self.client.force_login(self.a)
        self.assertEqual(self.client.post(reverse("live:recording_save", args=[s.pk]), {"recording_url": "https://x.example/v"}).status_code, 404)
        self.client.force_login(self.lead)
        self.assertEqual(self.client.post(reverse("live:recording_save", args=[s.pk]), {"recording_url": "https://x.example/v"}).status_code, 404)

    def test_link_must_be_https_and_not_both(self):
        s = self.session()
        LiveSession.objects.filter(pk=s.pk).update(starts_at=timezone.now() - timedelta(hours=3))
        s.refresh_from_db()
        for url in ("http://x.example/v", "javascript:alert(1)", "n'importe quoi"):
            with self.assertRaises(services.LiveError):
                services.set_recording(self.prof, s, url=url)
        with self.assertRaises(services.LiveError):
            services.set_recording(self.prof, s, SimpleUploadedFile("c.mp4", MP4), "https://x.example/v")
        services.set_recording(self.prof, s, url="https://x.example/v")
        s.refresh_from_db()
        self.assertEqual(s.recording_url, "https://x.example/v")

    def test_invalid_video_rejected_and_future_session_refused(self):
        s = self.session()
        with self.assertRaises(services.LiveError):
            services.set_recording(self.prof, s, url="https://x.example/v")  # pas encore eu lieu
        LiveSession.objects.filter(pk=s.pk).update(starts_at=timezone.now() - timedelta(hours=3))
        s.refresh_from_db()
        with self.assertRaises(services.LiveError):
            services.set_recording(self.prof, s, SimpleUploadedFile("c.mp4", b"pas une video"))

    def test_remove_recording(self):
        s = self.session()
        LiveSession.objects.filter(pk=s.pk).update(starts_at=timezone.now() - timedelta(hours=3))
        s.refresh_from_db()
        services.set_recording(self.prof, s, SimpleUploadedFile("c.mp4", MP4))
        services.remove_recording(self.prof, s)
        s.refresh_from_db()
        self.assertFalse(s.has_recording)

    def test_will_record_notice_shown(self):
        s = self.session(will_record=True)
        services.book(self.a, s)
        self.client.force_login(self.a)
        self.assertContains(self.client.get(reverse("live:room", args=[s.pk])), "sera enregistrée")

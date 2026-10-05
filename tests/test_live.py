from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from courses.models import Course, CourseTeacher, Lesson, Module
from learning.models import Enrollment
from live import services
from live.models import LiveSession

PW = "pw-Solide-123"


class Base(TestCase):
    def setUp(self):
        self.lead = User.objects.create_user("lead", "l@x.co", PW, role="instructor")
        self.prof = User.objects.create_user("prof", "p@x.co", PW, role="instructor")
        self.a = User.objects.create_user("a", "a@x.co", PW)
        self.b = User.objects.create_user("b", "b@x.co", PW)
        self.c = User.objects.create_user("c", "c@x.co", PW)
        self.course = Course.objects.create(instructor=self.lead, title="Django", price="50", is_published=True)
        Lesson.objects.create(module=Module.objects.create(course=self.course, title="M", order=1), title="L", kind="text", content="x", order=1)
        CourseTeacher.objects.create(course=self.course, teacher=self.prof, status="accepted")
        Enrollment.objects.create(user=self.a, course=self.course, teacher=self.prof)
        Enrollment.objects.create(user=self.b, course=self.course, teacher=self.prof)
        Enrollment.objects.create(user=self.c, course=self.course, teacher=self.lead)  # a choisi un autre professeur

    def session(self, **kw):
        args = dict(teacher=self.prof, course=self.course, kind="group", title="Classe", description="",
                    starts_at=timezone.now() + timedelta(days=1), duration=60)
        args.update(kw)
        return services.create_session(**args)


class ServiceTests(Base):
    def test_only_teacher_of_course_can_create_and_students_are_notified(self):
        s = self.session()
        self.assertEqual(self.a.notifications.count(), 1)
        self.assertEqual(self.c.notifications.count(), 0)  # étudiant d'un autre professeur
        with self.assertRaises(services.LiveError):
            self.session(teacher=self.a)
        self.assertTrue(s.pk)

    def test_validation(self):
        for kw in ({"title": " "}, {"starts_at": timezone.now() - timedelta(hours=1)}, {"duration": 5}):
            with self.assertRaises(services.LiveError):
                self.session(**kw)

    def test_booking_rules(self):
        s = self.session(capacity=1)
        services.book(self.a, s)
        with self.assertRaises(services.LiveError):
            services.book(self.a, s)  # déjà inscrit
        with self.assertRaises(services.LiveError):
            services.book(self.b, s)  # complet
        with self.assertRaises(services.LiveError):
            services.book(self.c, s)  # pas l'étudiant de ce professeur

    def test_one_to_one_has_single_seat(self):
        s = self.session(kind="one")
        services.book(self.a, s)
        with self.assertRaises(services.LiveError):
            services.book(self.b, s)

    def test_room_window_and_access(self):
        s = self.session()
        self.assertFalse(s.is_open())
        self.assertTrue(s.is_open(s.starts_at - timedelta(minutes=10)))
        self.assertFalse(s.is_open(s.ends_at + timedelta(hours=1)))
        services.book(self.a, s)
        self.assertTrue(services.can_join(self.a, s))
        self.assertFalse(services.can_join(self.b, s))
        self.assertTrue(services.can_join(self.prof, s))

    def test_cancel_notifies_bookers(self):
        s = self.session()
        services.book(self.a, s)
        services.cancel(s)
        with self.assertRaises(services.LiveError):
            services.book(self.b, s)
        self.assertTrue(self.a.notifications.filter(title__startswith="Séance annulée").exists())

    def test_reminders_sent_once(self):
        s = self.session(starts_at=timezone.now() + timedelta(minutes=30))
        services.book(self.a, s)
        self.assertEqual(services.send_reminders(), 1)
        self.assertEqual(services.send_reminders(), 0)


class ViewTests(Base):
    def test_room_needs_booking_and_url_uses_unguessable_room(self):
        s = self.session(starts_at=timezone.now() + timedelta(minutes=5))
        url = reverse("live:room", args=[s.pk])
        self.client.login(username="a", password=PW)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.post(reverse("live:book", args=[s.pk]))
        r = self.client.get(url)
        self.assertContains(r, s.room)
        self.assertGreater(len(s.room), 16)

    def test_schedule_page_and_create_form(self):
        self.client.login(username="prof", password=PW)
        when = (timezone.localtime() + timedelta(days=2)).strftime("%Y-%m-%dT%H:%M")
        self.client.post(reverse("live:create"), {"course": self.course.pk, "kind": "group", "title": "Q&R", "starts_at": when, "duration": 45})
        self.assertEqual(LiveSession.objects.get().title, "Q&R")
        self.assertContains(self.client.get(reverse("live:schedule")), "Q&amp;R")

    def test_only_owner_cancels(self):
        s = self.session()
        self.client.login(username="lead", password=PW)
        self.assertEqual(self.client.post(reverse("live:cancel", args=[s.pk])).status_code, 404)


class ApiTests(Base):
    def test_list_and_book(self):
        s = self.session()
        self.client.login(username="a", password=PW)
        data = self.client.get("/api/live/").json()
        self.assertEqual([d["id"] for d in data], [s.pk])
        self.assertIsNone(data[0]["join_url"])
        self.assertEqual(self.client.post(f"/api/live/{s.pk}/book/").status_code, 201)
        self.client.login(username="c", password=PW)
        self.assertEqual(self.client.get("/api/live/").json(), [])

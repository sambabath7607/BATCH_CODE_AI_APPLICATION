from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from chat import services
from chat.models import Message
from courses.models import Course, CourseTeacher, Lesson, Module
from learning.models import Enrollment

PW = "pw-Solide-123"


class Base(TestCase):
    def setUp(self):
        self.lead = User.objects.create_user("lead", "l@x.co", PW, role="instructor")
        self.prof = User.objects.create_user("prof", "p@x.co", PW, role="instructor")
        self.eleve = User.objects.create_user("eleve", "e@x.co", PW)
        self.autre = User.objects.create_user("autre", "a@x.co", PW)
        self.course = Course.objects.create(instructor=self.lead, title="Django", price="50", is_published=True)
        Lesson.objects.create(module=Module.objects.create(course=self.course, title="M", order=1), title="L", kind="text", content="x", order=1)
        CourseTeacher.objects.create(course=self.course, teacher=self.prof, status="accepted")
        Enrollment.objects.create(user=self.eleve, course=self.course, teacher=self.prof)


class ServiceTests(Base):
    def test_student_opens_thread_with_chosen_teacher(self):
        conv = services.open_conversation(self.eleve, self.course)
        self.assertEqual(conv.teacher, self.prof)
        self.assertEqual(services.open_conversation(self.eleve, self.course).pk, conv.pk)  # pas de doublon

    def test_non_student_cannot_open(self):
        with self.assertRaises(services.ChatError):
            services.open_conversation(self.autre, self.course)

    def test_teacher_can_write_only_to_own_students(self):
        services.open_conversation(self.prof, self.course, self.eleve)
        with self.assertRaises(services.ChatError):
            services.open_conversation(self.lead, self.course, self.eleve)  # l'étudiant a choisi un autre professeur

    def test_send_notifies_and_marks_read(self):
        conv = services.open_conversation(self.eleve, self.course)
        services.send(conv, self.eleve, "Bonjour")
        self.assertEqual(self.prof.notifications.count(), 1)
        self.assertEqual(conv.unread_for(self.prof), 1)
        services.mark_read(conv, self.prof)
        self.assertEqual(conv.unread_for(self.prof), 0)

    def test_limits(self):
        conv = services.open_conversation(self.eleve, self.course)
        with self.assertRaises(services.ChatError):
            services.send(conv, self.eleve, "  ")
        with self.assertRaises(services.ChatError):
            services.send(conv, self.eleve, "x" * 2001)
        for _ in range(services.MAX_PER_HOUR):
            services.send(conv, self.eleve, "a")
        with self.assertRaises(services.ChatError):
            services.send(conv, self.eleve, "a")

    def test_closed_after_enrollment_removed(self):
        conv = services.open_conversation(self.eleve, self.course)
        Enrollment.objects.all().delete()
        with self.assertRaises(services.ChatError):
            services.send(conv, self.eleve, "Bonjour")


class ViewTests(Base):
    def test_third_party_cannot_read_and_text_is_escaped(self):
        conv = services.open_conversation(self.eleve, self.course)
        services.send(conv, self.eleve, "<script>alert(1)</script>")
        url = reverse("chat:thread", args=[conv.pk])
        self.client.login(username="autre", password=PW)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.login(username="lead", password=PW)
        self.assertEqual(self.client.get(url).status_code, 404)  # même le responsable : fil privé
        self.client.login(username="prof", password=PW)
        r = self.client.get(url)
        self.assertNotContains(r, "<script>alert(1)</script>")
        self.assertContains(r, "&lt;script&gt;")

    def test_post_through_web_and_api(self):
        self.client.login(username="eleve", password=PW)
        r = self.client.post(reverse("chat:start", args=[self.course.pk]))
        conv_url = r["Location"]
        self.client.post(conv_url, {"body": "Question"})
        self.assertEqual(Message.objects.count(), 1)
        self.client.post(f"/api/courses/{self.course.pk}/conversation/")  # session CSRF-exempt pour test client
        self.assertEqual(self.client.get("/api/conversations/").json()[0]["course"]["id"], self.course.pk)

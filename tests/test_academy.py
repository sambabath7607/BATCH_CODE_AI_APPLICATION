"""Batch Academy : pages publiques, redirections vers les pages existantes, espace étudiant, progression."""
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from courses.models import Course, Lesson, Module
from learning.models import Enrollment, LessonProgress


def make_course(teacher, title, price="0", category=None, published=True, lessons=4):
    course = Course.objects.create(instructor=teacher, title=title, price=Decimal(price), category=category, is_published=published)
    module = Module.objects.create(course=course, title="Module 1", order=1)
    items = [Lesson.objects.create(module=module, title=f"Leçon {i}", order=i) for i in range(lessons)]
    return course, items


class AcademyPublicTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user("prof", "prof@x.co", "pw-Solide-123", role="instructor")
        self.python, _ = make_course(self.teacher, "Python pour débutants")
        self.django, _ = make_course(self.teacher, "Django avancé", price="49")
        make_course(self.teacher, "Python caché", published=False)

    def test_home_lists_tracks_and_counts(self):
        r = self.client.get(reverse("academy:home"))
        self.assertContains(r, "Batch Academy")
        self.assertContains(r, "Python pour débutants")
        self.assertNotContains(r, "Python caché")
        self.assertEqual(r.context["counts"], {"free": 1, "paid": 1})

    def test_track_page(self):
        r = self.client.get(reverse("academy:courses"), {"piste": "django"})
        self.assertContains(r, "Django avancé")
        self.assertNotContains(r, "Python pour débutants")

    def test_redirects_keep_canonical_pages(self):
        self.assertRedirects(self.client.get(reverse("academy:courses")), reverse("courses:list"), status_code=301)
        r = self.client.get(reverse("academy:course_detail", args=[self.python.slug]))
        self.assertRedirects(r, self.python.get_absolute_url(), status_code=301)
        self.assertRedirects(self.client.get(reverse("academy:learning_paths")), reverse("learning:paths"), status_code=301)

    def test_instructors_page(self):
        r = self.client.get(reverse("academy:instructors"))
        self.assertContains(r, "prof")


class StudentSpaceTests(TestCase):
    def setUp(self):
        teacher = User.objects.create_user("prof", "prof@x.co", "pw-Solide-123", role="instructor")
        self.student = User.objects.create_user("eleve", "eleve@x.co", "pw-Solide-123")
        self.course, self.lessons = make_course(teacher, "Python pour débutants", lessons=4)
        self.enrollment = Enrollment.objects.create(user=self.student, course=self.course)
        for lesson in self.lessons[:2]:
            LessonProgress.objects.create(enrollment=self.enrollment, lesson=lesson, completed=True)

    def test_student_pages_require_login(self):
        for name in ("academy:dashboard", "academy:progress", "academy:certificates"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 302)

    def test_progress_is_computed_in_bulk(self):
        from academy.services import progress_overview

        with self.assertNumQueries(4):
            rows, summary = progress_overview(self.student)
        self.assertEqual(rows[0]["percent"], 50)
        self.assertEqual(summary["lessons"], 2)

    def test_dashboard_progress_and_certificates(self):
        self.client.force_login(self.student)
        r = self.client.get(reverse("academy:dashboard"))
        self.assertContains(r, "Python pour débutants")
        r = self.client.get(reverse("academy:progress"))
        self.assertContains(r, "2 / 4")
        self.enrollment.issue_certificate()
        r = self.client.get(reverse("academy:certificates"))
        self.assertContains(r, self.enrollment.certificate_code)
        self.assertRedirects(self.client.get(reverse("academy:my_courses")), reverse("learning:my_courses"))

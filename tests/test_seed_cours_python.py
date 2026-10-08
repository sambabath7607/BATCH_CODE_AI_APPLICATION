from django.core.management import call_command
from django.test import TestCase

from accounts.models import User
from courses.models import Course, Lesson
from learning.models import Quiz


class SeedCoursPythonTests(TestCase):
    def test_creates_free_published_course_with_quizzes_once(self):
        User.objects.create_superuser("admin", "a@x.co", "pw-Solide-123")
        call_command("seed_cours_python", stdout=open(__import__("os").devnull, "w"))
        call_command("seed_cours_python", stdout=open(__import__("os").devnull, "w"))  # rejouable
        course = Course.objects.get()
        self.assertTrue(course.is_published)
        self.assertTrue(course.is_free)
        self.assertEqual(course.modules.count(), 12)  # 2 chapitres de départ + 10 chapitres de la suite
        # départ + leçons et exercices de la suite + un quiz par chapitre + le devoir des dictionnaires
        self.assertEqual(Lesson.objects.filter(module__course=course).count(), 11 + 53 + 10 + 1)
        self.assertEqual(Quiz.objects.filter(lesson__module__course=course).count(), 12)
        self.assertEqual(self.client.get(course.get_absolute_url()).status_code, 200)

    def test_adds_missing_chapters_to_an_existing_course(self):
        User.objects.create_superuser("admin", "a@x.co", "pw-Solide-123")
        call_command("seed_cours_python", stdout=open(__import__("os").devnull, "w"))
        course = Course.objects.get()
        course.modules.filter(order__gt=2).delete()  # comme un cours créé avant l'ajout de la suite
        call_command("seed_cours_python", stdout=open(__import__("os").devnull, "w"))
        self.assertEqual(course.modules.count(), 12)
        # chaque leçon a pour prérequis la précédente : le parcours reste continu d'un chapitre à l'autre
        lessons = list(Lesson.objects.filter(module__course=course).order_by("module__order", "order"))
        for previous, lesson in zip(lessons, lessons[1:]):
            self.assertEqual(lesson.prerequisite_id, previous.pk, lesson.title)

    def test_student_can_follow_lessons_and_pass_quiz(self):
        from django.urls import reverse
        from learning.models import Enrollment, LessonProgress
        User.objects.create_superuser("admin", "a@x.co", "pw-Solide-123")
        call_command("seed_cours_python", stdout=open(__import__("os").devnull, "w"))
        course = Course.objects.get()
        User.objects.create_user("eleve", "e@x.co", "pw-Solide-123")
        self.client.login(username="eleve", password="pw-Solide-123")
        self.client.post(reverse("marketplace:buy", args=[course.pk]))  # cours gratuit : inscription immédiate
        enr = Enrollment.objects.get(user__username="eleve", course=course)
        # l'élève suit les leçons dans l'ordre : chacune s'ouvre une fois la précédente terminée
        for lesson in Lesson.objects.filter(module__course=course).order_by("module__order", "order"):
            self.assertEqual(self.client.get(lesson.get_absolute_url()).status_code, 200, lesson.title)
            if lesson.kind == Lesson.Kind.QUIZ:
                answers = {f"q{q.pk}": q.choices.get(is_correct=True).pk for q in lesson.quiz.questions.all()}
                self.client.post(reverse("learning:quiz_submit", args=[course.slug, lesson.pk]), answers)
            elif lesson.kind == Lesson.Kind.ASSIGNMENT:
                self.client.post(reverse("learning:assignment_submit", args=[course.slug, lesson.pk]), {"text": "nom = 'Awa'"})
            else:
                self.client.post(reverse("learning:lesson_complete", args=[course.slug, lesson.pk]))
            self.assertTrue(LessonProgress.objects.get(enrollment=enr, lesson=lesson).completed, lesson.title)
        enr.refresh_from_db()
        self.assertFalse(enr.is_completed)  # le devoir doit encore être corrigé et réussi


class SeedCoursPooTests(TestCase):
    def test_creates_poo_course_one_chapter_per_pillar(self):
        from courses.models import Module
        User.objects.create_superuser("admin", "a@x.co", "pw-Solide-123")
        call_command("seed_cours_poo", stdout=open(__import__("os").devnull, "w"))
        call_command("seed_cours_poo", stdout=open(__import__("os").devnull, "w"))  # rejouable
        course = Course.objects.get(title="La programmation orientée objet (POO) en Python")
        self.assertTrue(course.is_published and course.is_free)
        titles = list(Module.objects.filter(course=course).order_by("order").values_list("title", flat=True))
        self.assertEqual(len(titles), 5)
        for n in range(1, 6):
            self.assertIn(f"Pilier {n}", titles[n - 1])
        lessons = Lesson.objects.filter(module__course=course)
        self.assertEqual(lessons.count(), 14 + 5 + 1)  # leçons et exercices + un quiz par pilier + le devoir
        self.assertEqual(lessons.filter(kind=Lesson.Kind.CODE).count(), 5)
        first = lessons.order_by("module__order", "order").first()
        self.assertTrue(first.is_preview)
        self.assertEqual(self.client.get(first.get_absolute_url()).status_code, 200)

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
        from accounts.management.commands.seed_cours_python import SUITE
        # leçons et exercices + un quiz par chapitre + les devoirs
        attendu = sum(len(c["lecons"]) + 1 + ("devoir" in c) for c in SUITE)
        self.assertEqual(Lesson.objects.filter(module__course=course).count(), attendu)
        self.assertEqual(Quiz.objects.filter(lesson__module__course=course).count(), 12)
        self.assertEqual(self.client.get(course.get_absolute_url()).status_code, 200)

    def test_renames_course_created_under_old_title(self):
        from accounts.management.commands.seed_cours_python import ANCIENS_TITRES, TITLE
        User.objects.create_superuser("admin", "a@x.co", "pw-Solide-123")
        call_command("seed_cours_python", stdout=open(__import__("os").devnull, "w"))
        course = Course.objects.get()
        Course.objects.filter(pk=course.pk).update(title=ANCIENS_TITRES[0])  # comme le cours déjà en ligne
        call_command("seed_cours_python", stdout=open(__import__("os").devnull, "w"))
        renomme = Course.objects.get()  # pas de deuxième cours créé
        self.assertEqual((renomme.pk, renomme.title, renomme.slug), (course.pk, TITLE, course.slug))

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
        from accounts.management.commands._cours_python_poo import MODULES
        self.assertEqual(lessons.count(), sum(len(c["lecons"]) + 1 + ("devoir" in c) for c in MODULES))
        self.assertEqual(lessons.filter(kind=Lesson.Kind.CODE).count(), 5)
        first = lessons.order_by("module__order", "order").first()
        self.assertTrue(first.is_preview)
        self.assertEqual(self.client.get(first.get_absolute_url()).status_code, 200)


class ReinitialiserTests(TestCase):
    def test_reinitialiser_rebuilds_all_chapters_but_keeps_course(self):
        User.objects.create_superuser("admin", "a@x.co", "pw-Solide-123")
        call_command("seed_cours_python", stdout=open(__import__("os").devnull, "w"))
        course = Course.objects.get()
        premiere = Lesson.objects.filter(module__course=course).order_by("module__order", "order").first()
        Lesson.objects.filter(module__course=course, module__order=3).update(content="ancien contenu")
        call_command("seed_cours_python", "--reinitialiser", stdout=open(__import__("os").devnull, "w"))
        self.assertEqual(Course.objects.get().pk, course.pk)  # le cours (et ses inscriptions) est gardé
        self.assertFalse(Lesson.objects.filter(pk=premiere.pk).exists())  # toutes les leçons sont recréées
        self.assertTrue(Lesson.objects.filter(module__course=course).order_by("module__order", "order").first().is_preview)
        self.assertFalse(Lesson.objects.filter(module__course=course, content="ancien contenu").exists())
        self.assertEqual(course.modules.count(), 12)

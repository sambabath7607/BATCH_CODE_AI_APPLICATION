"""Formation Django : création, insertion des nouveaux chapitres sans perte de progression, contenu bien formé."""
import ast
import os

from django.core.management import call_command
from django.test import SimpleTestCase, TestCase

from accounts.management.commands import _cours_django_3, _cours_django_4
from accounts.management.commands._cours_django_pratique import SOLUTIONS as SOLUTIONS_PRATIQUE
from accounts.management.commands.seed_cours_django import ANCIENS_TITRES, ORIGINE, SUITE, TITLE
from accounts.management.commands.seed_cours_python import _add_suite
from accounts.models import User
from courses.models import Course, Lesson
from learning.models import Enrollment, LessonProgress, Quiz
from learning.templatetags.lecon import blocs, lecon_html

SOLUTIONS = {**SOLUTIONS_PRATIQUE, **_cours_django_3.SOLUTIONS, **_cours_django_4.SOLUTIONS}


class SeedCoursDjangoTests(TestCase):
    def test_creates_course_with_one_quiz_per_chapter(self):
        User.objects.create_superuser("admin", "a@x.co", "pw-Solide-123")
        call_command("seed_cours_django", stdout=open(os.devnull, "w"))
        call_command("seed_cours_django", stdout=open(os.devnull, "w"))  # rejouable
        course = Course.objects.get(title=TITLE)
        self.assertTrue(course.is_published and course.is_free)
        self.assertEqual(course.modules.count(), 20)
        lessons = Lesson.objects.filter(module__course=course)
        # leçons et exercices + un quiz par chapitre + les devoirs du projet
        self.assertEqual(lessons.count(), sum(len(c["lecons"]) + 1 + ("devoir" in c) for c in SUITE))
        self.assertEqual(lessons.filter(kind=Lesson.Kind.QUIZ).count(), 20)
        self.assertEqual(lessons.filter(kind=Lesson.Kind.CODE).count(), 20)
        self.assertEqual(lessons.filter(kind=Lesson.Kind.ASSIGNMENT).count(), 6)
        self.assertEqual(Quiz.objects.filter(lesson__module__course=course, pass_mark=60).count(), 20)
        self.assertEqual([m.title for m in course.modules.order_by("order")], [c["titre"] for c in SUITE])
        self.assertTrue(lessons.filter(title="Les signaux : réagir à un événement").exists())
        first = lessons.order_by("module__order", "order").first()
        self.assertTrue(first.is_preview)
        self.assertEqual(self.client.get(first.get_absolute_url()).status_code, 200)

    def test_existing_course_gets_new_chapters_in_place_and_keeps_progress(self):
        """La formation déjà en ligne (12 chapitres, ancien titre) reçoit les 8 chapitres à leur place."""
        admin = User.objects.create_superuser("admin", "a@x.co", "pw-Solide-123")
        course = Course.objects.create(instructor=admin, title=ANCIENS_TITRES[0], price=0, is_published=True)
        anciens = [dict(titre=f"Django {n} · {c['nom']}", lecons=c["lecons"], quiz=c["quiz"], titre_quiz="Quiz : " + c["nom"],
                        **({"devoir": c["devoir"]} if "devoir" in c else {})) for n, c in enumerate(ORIGINE, 1)]
        _add_suite(course, anciens)
        eleve = User.objects.create_user("eleve", "e@x.co", "pw-Solide-123")
        enrollment = Enrollment.objects.create(user=eleve, course=course)
        signaux = Lesson.objects.get(module__course=course, title="Les signaux : réagir à un événement")
        LessonProgress.objects.create(enrollment=enrollment, lesson=signaux, completed=True)
        avant = set(Lesson.objects.filter(module__course=course).values_list("pk", flat=True))

        call_command("seed_cours_django", stdout=open(os.devnull, "w"))

        course.refresh_from_db()
        self.assertEqual(course.title, TITLE)
        self.assertEqual(Course.objects.count(), 1)
        self.assertEqual([m.title for m in course.modules.order_by("order")], [c["titre"] for c in SUITE])
        # aucune leçon existante n'a été supprimée ni recréée, et la progression est intacte
        self.assertTrue(avant <= set(Lesson.objects.filter(module__course=course).values_list("pk", flat=True)))
        self.assertTrue(LessonProgress.objects.filter(enrollment=enrollment, lesson=signaux, completed=True).exists())
        self.assertEqual(signaux.module.__class__.objects.get(pk=signaux.module_id).title, "Django 11 · L'ORM : relations et QuerySet")
        # le parcours reste continu : chaque leçon a pour prérequis la précédente, dans le nouvel ordre
        lessons = list(Lesson.objects.filter(module__course=course).order_by("module__order", "order"))
        self.assertIsNone(lessons[0].prerequisite_id)
        for previous, lesson in zip(lessons, lessons[1:]):
            self.assertEqual(lesson.prerequisite_id, previous.pk, lesson.title)


    def test_reinitialiser_keeps_hand_made_chapters_and_enrollments(self):
        """Comme en ligne : l'ancienne formation à 18 chapitres, un chapitre ajouté à la main, un élève inscrit."""
        from courses.models import Module
        admin = User.objects.create_superuser("admin", "a@x.co", "pw-Solide-123")
        course = Course.objects.create(instructor=admin, title=TITLE, price=0, is_published=True)
        anciens = [dict(titre=f"Django {n} · Ancien chapitre {n}", lecons=[("texte", f"Leçon {n}", "Texte")],
                        quiz=ORIGINE[0]["quiz"], titre_quiz=f"Quiz : ancien {n}") for n in range(1, 19)]
        _add_suite(course, anciens)
        Module.objects.create(course=course, title="Cours en pptx", order=100)       # ajouté à la main
        eleve = User.objects.create_user("batch", "b@x.co", "pw-Solide-123")
        enrollment = Enrollment.objects.create(user=eleve, course=course)

        call_command("seed_cours_django", "--reinitialiser", stdout=open(os.devnull, "w"))

        titres = [m.title for m in course.modules.order_by("order")]
        self.assertEqual(titres, [c["titre"] for c in SUITE] + ["Cours en pptx"])   # le chapitre ajouté à la main reste, à la fin
        self.assertFalse(course.modules.filter(title__startswith="Django 1 · Ancien").exists())
        self.assertTrue(Enrollment.objects.filter(pk=enrollment.pk, course=course).exists())
        self.assertEqual(Course.objects.count(), 1)


class ContenuCoursDjangoTests(SimpleTestCase):
    def lecons(self):
        for chapitre in SUITE:
            for lecon in chapitre["lecons"]:
                yield chapitre["titre"], lecon[1], lecon[2]

    def test_blocks_are_closed_and_python_parses(self):
        codes = 0
        for chapitre, titre, contenu in self.lecons():
            for genre, texte in blocs(contenu):
                with self.subTest(chapitre=chapitre, lecon=titre):
                    if genre == "texte":
                        self.assertNotIn("```", texte)
                    if genre == "code":
                        codes += 1
                        ast.parse(texte)  # indentation et syntaxe correctes
        self.assertGreater(codes, 120)

    def test_html_blocks_use_template_coloring(self):
        html = lecon_html("```html\n<form method=\"post\">{% csrf_token %}{{ form.as_p }}</form>\n```")
        self.assertIn('<pre class="lecon-code lecon-html">', html)
        self.assertIn('<span class="nt">', html)   # balise HTML colorée
        self.assertIn('<span class="k">csrf_token', html)  # balise Django colorée
        self.assertNotIn("<form", html)            # le HTML de l'exemple est échappé, jamais interprété

    def test_each_quiz_question_has_exactly_one_right_answer(self):
        for chapitre in SUITE:
            for texte, explication, choix in chapitre["quiz"]:
                with self.subTest(chapitre=chapitre["titre"], question=texte):
                    self.assertTrue(explication)
                    self.assertGreaterEqual(len(choix), 3)
                    self.assertEqual(sum(ok for _, ok in choix), 1)

    def test_no_statistics_left_in_first_chapters(self):
        import re
        for chapitre in SUITE[:2]:
            for lecon in chapitre["lecons"]:
                self.assertFalse(re.search(r"\d+ ?%", lecon[2]), lecon[1])

    def test_exercises_solutions_give_expected_output_and_starters_do_not(self):
        import contextlib
        import io

        def sortie(code):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                exec(code, {})
            return "\n".join(l.rstrip() for l in buf.getvalue().strip().splitlines())

        exercices = [l for c in SUITE for l in c["lecons"] if l[0] == "code"]
        self.assertEqual(len(exercices), 20)
        for _, titre, consigne, depart, attendu in exercices:
            with self.subTest(exercice=titre):
                self.assertEqual(sortie(SOLUTIONS[titre]), attendu)   # l'exercice a une solution qui marche
                self.assertNotEqual(sortie(depart), attendu)          # le code de départ tourne, mais n'est pas déjà la réponse

"""Formation Django tirée de la présentation : création, contenu bien formé, coloration du HTML."""
import ast
import os

from django.core.management import call_command
from django.test import SimpleTestCase, TestCase

from accounts.management.commands.seed_cours_django import SUITE, TITLE
from accounts.models import User
from courses.models import Course, Lesson
from learning.models import Quiz
from accounts.management.commands._cours_django_pratique import SOLUTIONS
from learning.templatetags.lecon import blocs, lecon_html


class SeedCoursDjangoTests(TestCase):
    def test_creates_course_with_one_quiz_per_chapter(self):
        User.objects.create_superuser("admin", "a@x.co", "pw-Solide-123")
        call_command("seed_cours_django", stdout=open(os.devnull, "w"))
        call_command("seed_cours_django", stdout=open(os.devnull, "w"))  # rejouable
        course = Course.objects.get(title=TITLE)
        self.assertTrue(course.is_published and course.is_free)
        self.assertEqual(course.modules.count(), 12)
        lessons = Lesson.objects.filter(module__course=course)
        # leçons et exercices + un quiz par chapitre + les devoirs du projet
        self.assertEqual(lessons.count(), sum(len(c["lecons"]) + 1 + ("devoir" in c) for c in SUITE))
        self.assertEqual(lessons.filter(kind=Lesson.Kind.QUIZ).count(), 12)
        self.assertEqual(lessons.filter(kind=Lesson.Kind.CODE).count(), 9)
        self.assertEqual(lessons.filter(kind=Lesson.Kind.ASSIGNMENT).count(), 4)
        self.assertEqual(Quiz.objects.filter(lesson__module__course=course, pass_mark=60).count(), 12)
        self.assertTrue(lessons.filter(title="Les signaux (signals)").exists())
        first = lessons.order_by("module__order", "order").first()
        self.assertTrue(first.is_preview)
        self.assertEqual(self.client.get(first.get_absolute_url()).status_code, 200)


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
        self.assertGreater(codes, 60)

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
        self.assertEqual(len(exercices), 9)
        for _, titre, consigne, depart, attendu in exercices:
            with self.subTest(exercice=titre):
                self.assertEqual(sortie(SOLUTIONS[titre]), attendu)   # l'exercice a une solution qui marche
                self.assertNotEqual(sortie(depart), attendu)          # le code de départ tourne, mais n'est pas déjà la réponse

"""Formation HTML et CSS : création, exercices avec aperçu, contenu bien formé, coloration du CSS."""
import os
from html.parser import HTMLParser

from django.core.management import call_command
from django.test import SimpleTestCase, TestCase

from accounts.management.commands.seed_cours_html import SUITE, TITLE
from accounts.models import User
from courses.models import Course, Lesson
from learning.models import Quiz
from learning.templatetags.lecon import blocs, lecon_html

ORPHELINES = {"br", "img", "input", "meta", "link", "hr"}


class Balises(HTMLParser):
    """Vérifie que chaque balise ouverte est refermée, dans le bon ordre."""
    def __init__(self):
        super().__init__()
        self.pile, self.erreurs = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in ORPHELINES:
            self.pile.append(tag)

    def handle_endtag(self, tag):
        if not self.pile or self.pile.pop() != tag:
            self.erreurs.append(tag)


class SeedCoursHtmlTests(TestCase):
    def test_creates_course_with_previews_quizzes_and_assignments(self):
        User.objects.create_superuser("admin", "a@x.co", "pw-Solide-123")
        call_command("seed_cours_html", stdout=open(os.devnull, "w"))
        call_command("seed_cours_html", stdout=open(os.devnull, "w"))  # rejouable
        course = Course.objects.get(title=TITLE)
        self.assertTrue(course.is_published and course.is_free)
        self.assertEqual(course.level, Course.Level.BEGINNER)
        self.assertEqual(course.modules.count(), 11)
        lessons = Lesson.objects.filter(module__course=course)
        self.assertEqual(lessons.count(), sum(len(c["lecons"]) + 1 + ("devoir" in c) for c in SUITE))
        self.assertEqual(Quiz.objects.filter(lesson__module__course=course, pass_mark=60).count(), 11)
        self.assertEqual(lessons.filter(kind=Lesson.Kind.ASSIGNMENT).count(), 5)
        codes = lessons.filter(kind=Lesson.Kind.CODE)
        self.assertEqual(set(codes.values_list("code_language", flat=True)), {"html", "css"})
        # un exercice CSS reçoit la page HTML à mettre en forme
        self.assertFalse(codes.filter(code_language="css", code_context="").exists())
        self.assertTrue(lessons.filter(title="Quiz : Les formulaires").exists())
        first = lessons.order_by("module__order", "order").first()
        self.assertTrue(first.is_preview)
        self.assertEqual(self.client.get(first.get_absolute_url()).status_code, 200)

    def test_python_exercises_keep_python_language(self):
        """Les tuples d'exercice à 5 éléments (cours Python, Django) restent en Python."""
        from accounts.management.commands.seed_cours_python import _add_suite
        owner = User.objects.create_superuser("admin", "a@x.co", "pw-Solide-123")
        course = Course.objects.create(instructor=owner, title="Essai", price=0)
        _add_suite(course, [{"titre": "C", "lecons": [("code", "Ex", "Consigne", "print(1)", "1")]}])
        self.assertEqual(Lesson.objects.get(title="Ex").code_language, "python")


class ContenuCoursHtmlTests(SimpleTestCase):
    def test_blocks_are_closed_and_html_examples_are_well_nested(self):
        for chapitre in SUITE:
            for lecon in chapitre["lecons"]:
                if lecon[0] != "texte":
                    continue
                for genre, texte in blocs(lecon[2]):
                    with self.subTest(lecon=lecon[1]):
                        if genre == "texte":
                            self.assertNotIn("```", texte)
                        if genre == "css":
                            self.assertEqual(texte.count("{"), texte.count("}"))

    def test_exercises_starter_code_is_well_formed(self):
        exercices = [l for c in SUITE for l in c["lecons"] if l[0] == "code"]
        self.assertGreaterEqual(len(exercices), 11)
        for _, titre, consigne, depart, attendu, langage, *contexte in exercices:
            with self.subTest(exercice=titre):
                self.assertTrue(consigne and depart)
                if langage == "html":
                    p = Balises()
                    p.feed(depart)
                    self.assertEqual((p.erreurs, p.pile), ([], []))
                else:
                    self.assertEqual(depart.count("{"), depart.count("}"))
                    self.assertTrue(contexte and contexte[0].strip())

    def test_each_quiz_question_has_exactly_one_right_answer(self):
        for chapitre in SUITE:
            for texte, explication, choix in chapitre["quiz"]:
                with self.subTest(chapitre=chapitre["titre"], question=texte):
                    self.assertTrue(explication)
                    self.assertGreaterEqual(len(choix), 3)
                    self.assertEqual(sum(ok for _, ok in choix), 1)

    def test_css_blocks_are_colored_and_escaped(self):
        html = lecon_html("```css\nh1 {\n  color: blue;\n}\n```")
        self.assertIn('<pre class="lecon-code lecon-css">', html)
        self.assertIn('<span class="nt">h1</span>', html)  # sélecteur coloré
        self.assertNotIn("```", html)

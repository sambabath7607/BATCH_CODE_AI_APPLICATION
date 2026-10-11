"""Formation Django tirée de la présentation : création, contenu bien formé, coloration du HTML."""
import ast
import os

from django.core.management import call_command
from django.test import SimpleTestCase, TestCase

from accounts.management.commands.seed_cours_django import SUITE, TITLE
from accounts.models import User
from courses.models import Course, Lesson
from learning.templatetags.lecon import blocs, lecon_html


class SeedCoursDjangoTests(TestCase):
    def test_creates_course_without_invented_quizzes(self):
        User.objects.create_superuser("admin", "a@x.co", "pw-Solide-123")
        call_command("seed_cours_django", stdout=open(os.devnull, "w"))
        call_command("seed_cours_django", stdout=open(os.devnull, "w"))  # rejouable
        course = Course.objects.get(title=TITLE)
        self.assertTrue(course.is_published and course.is_free)
        self.assertEqual(course.modules.count(), 12)
        lessons = Lesson.objects.filter(module__course=course)
        self.assertEqual(lessons.count(), sum(len(c["lecons"]) for c in SUITE))
        self.assertFalse(lessons.exclude(kind=Lesson.Kind.TEXT).exists())  # la présentation n'a ni quiz ni exercice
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

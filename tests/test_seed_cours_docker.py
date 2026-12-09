"""Formation Docker : création, contenu bien formé, coloration des Dockerfile et des fichiers Compose."""
import os

from django.core.management import call_command
from django.test import SimpleTestCase, TestCase

from accounts.management.commands.seed_cours_docker import SUITE, TITLE
from accounts.models import User
from courses.models import Course, Lesson
from learning.models import Quiz
from learning.templatetags.lecon import blocs, lecon_html


class SeedCoursDockerTests(TestCase):
    def test_creates_course_with_quizzes_and_assignments(self):
        User.objects.create_superuser("admin", "a@x.co", "pw-Solide-123")
        call_command("seed_cours_docker", stdout=open(os.devnull, "w"))
        call_command("seed_cours_docker", stdout=open(os.devnull, "w"))  # rejouable
        course = Course.objects.get(title=TITLE)
        self.assertTrue(course.is_published and course.is_free)
        self.assertEqual(course.category.name, "DevOps")
        self.assertEqual(course.modules.count(), 10)
        lessons = Lesson.objects.filter(module__course=course)
        self.assertEqual(lessons.count(), sum(len(c["lecons"]) + 1 + ("devoir" in c) for c in SUITE))
        self.assertEqual(Quiz.objects.filter(lesson__module__course=course).count(), 10)
        self.assertEqual(lessons.filter(kind=Lesson.Kind.ASSIGNMENT).count(), 4)
        first = lessons.order_by("module__order", "order").first()
        self.assertTrue(first.is_preview)
        self.assertEqual(self.client.get(first.get_absolute_url()).status_code, 200)


class ContenuCoursDockerTests(SimpleTestCase):
    def test_blocks_are_closed_and_known(self):
        genres = set()
        for chapitre in SUITE:
            for _, titre, contenu in chapitre["lecons"]:
                for genre, texte in blocs(contenu):
                    genres.add(genre)
                    if genre == "texte":
                        with self.subTest(lecon=titre):
                            self.assertNotIn("```", texte)
        self.assertTrue({"bash", "dockerfile", "yaml"} <= genres)

    def test_each_quiz_question_has_exactly_one_right_answer(self):
        for chapitre in SUITE:
            for texte, explication, choix in chapitre["quiz"]:
                with self.subTest(chapitre=chapitre["titre"], question=texte):
                    self.assertTrue(explication)
                    self.assertGreaterEqual(len(choix), 3)
                    self.assertEqual(sum(ok for _, ok in choix), 1)

    def test_dockerfile_and_yaml_blocks_are_colored(self):
        html = lecon_html("```dockerfile\nFROM python:3.12-slim\n```\n```yaml\nservices:\n  web:\n    build: .\n```")
        self.assertIn('<pre class="lecon-code lecon-dockerfile">', html)
        self.assertIn('<pre class="lecon-code lecon-yaml">', html)
        self.assertIn('<span class="k">FROM</span>', html)
        self.assertNotIn("```", html)

    def test_definition_block_is_a_box_with_keyword(self):
        html = lecon_html("```definition\nVolume\nUn espace de stockage <géré> par Docker.\n```")
        self.assertIn('<div class="lecon-definition"><p class="lecon-mot">Volume</p>', html)
        self.assertIn("&lt;géré&gt;", html)
        self.assertNotIn("```", html)

    def test_each_lesson_starting_with_a_definition_uses_the_box(self):
        for chapitre in SUITE:
            for _, titre, contenu in chapitre["lecons"]:
                with self.subTest(lecon=titre):
                    self.assertFalse(contenu.startswith("Définition"))

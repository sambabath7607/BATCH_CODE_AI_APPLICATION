"""Formation JavaScript : création, structure des leçons (Définition, Syntaxe, Exemple), exercices exécutés avec Node."""
import json
import os
import shutil
import subprocess
import unittest

from django.core.management import call_command
from django.test import SimpleTestCase, TestCase

from accounts.management.commands._cours_js_pratique import SOLUTIONS
from accounts.management.commands.seed_cours_js import SUITE, TITLE
from accounts.models import User
from courses.models import Course, Lesson
from learning.models import Quiz
from learning.templatetags.lecon import blocs, lecon_html

# Le même environnement que l'éditeur du site (frontend/codelab.src.js, javascriptWorker) : console.log joint
# ses valeurs par un espace, un objet ou un tableau s'affiche en JSON, et le code tourne dans une fonction async.
EXECUTEUR = r"""
let code = "";
process.stdin.on("data", (d) => (code += d));
process.stdin.on("end", async () => {
  const fmt = (v) => (typeof v === "string" ? v : typeof v === "object" && v !== null ? JSON.stringify(v) : String(v));
  const log = (...args) => process.stdout.write(args.map(fmt).join(" ") + "\n");
  const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor;
  try {
    await new AsyncFunction("console", code)({ log, info: log, debug: log, warn: log, error: log });
  } catch (e) {
    process.stdout.write("ERREUR " + e.message + "\n");
  }
});
"""


def executer(code):
    sortie = subprocess.run(["node", "-e", EXECUTEUR], input=code, capture_output=True, text=True, encoding="utf-8",
                            timeout=20).stdout
    return "\n".join(ligne.rstrip() for ligne in sortie.replace("\r\n", "\n").split("\n")).rstrip("\n")


class SeedCoursJsTests(TestCase):
    def test_creates_course_with_quizzes_exercises_and_assignments(self):
        User.objects.create_superuser("admin", "a@x.co", "pw-Solide-123")
        call_command("seed_cours_js", stdout=open(os.devnull, "w"))
        call_command("seed_cours_js", stdout=open(os.devnull, "w"))  # rejouable
        course = Course.objects.get(title=TITLE)
        self.assertTrue(course.is_published and course.is_free)
        self.assertEqual(course.level, Course.Level.BEGINNER)
        self.assertEqual(course.modules.count(), 11)
        lessons = Lesson.objects.filter(module__course=course)
        self.assertEqual(lessons.count(), sum(len(c["lecons"]) + 1 + ("devoir" in c) for c in SUITE))
        self.assertEqual(Quiz.objects.filter(lesson__module__course=course, pass_mark=60).count(), 11)
        self.assertEqual(lessons.filter(kind=Lesson.Kind.ASSIGNMENT).count(), 5)
        codes = lessons.filter(kind=Lesson.Kind.CODE)
        self.assertEqual(codes.count(), 11)
        self.assertEqual(set(codes.values_list("code_language", flat=True)), {"javascript", "html"})
        self.assertTrue(lessons.filter(title="Quiz : Les boucles").exists())
        first = lessons.order_by("module__order", "order").first()
        self.assertTrue(first.is_preview)
        self.assertEqual(self.client.get(first.get_absolute_url()).status_code, 200)


class ContenuCoursJsTests(SimpleTestCase):
    def notions(self):
        """Les leçons qui présentent une notion (pas l'introduction générale ni les listes d'exercices)."""
        for chapitre in SUITE:
            for lecon in chapitre["lecons"]:
                if lecon[0] == "texte" and "Syntaxe :" in lecon[2]:
                    yield chapitre["titre"], lecon

    def test_lessons_follow_definition_syntax_example_plan(self):
        notions = list(self.notions())
        self.assertGreaterEqual(len(notions), 55)
        for chapitre, (_, titre, contenu) in notions:
            with self.subTest(chapitre=chapitre, lecon=titre):
                self.assertTrue(contenu.startswith("Définition :"))
                self.assertLess(contenu.index("Définition :"), contenu.index("Syntaxe :"))
                self.assertIn("Exemple", contenu[contenu.index("Syntaxe :"):])

    def test_each_chapter_ends_with_exercises_then_code(self):
        for chapitre in SUITE:
            with self.subTest(chapitre=chapitre["titre"]):
                avant_dernier, dernier = chapitre["lecons"][-2:]
                self.assertTrue(avant_dernier[1].startswith("Les exercices sur"))
                self.assertIn("Exo1", avant_dernier[2])
                self.assertEqual(dernier[0], "code")
                self.assertTrue(dernier[1].startswith("Code :"))

    def test_blocks_are_closed(self):
        for chapitre in SUITE:
            for lecon in chapitre["lecons"]:
                if lecon[0] != "texte":
                    continue
                for genre, texte in blocs(lecon[2]):
                    with self.subTest(lecon=lecon[1]):
                        if genre == "texte":
                            self.assertNotIn("```", texte)
                        if genre == "javascript":
                            self.assertEqual(texte.count("{"), texte.count("}"))

    def test_each_quiz_question_has_exactly_one_right_answer(self):
        for chapitre in SUITE:
            for texte, explication, choix in chapitre["quiz"]:
                with self.subTest(chapitre=chapitre["titre"], question=texte):
                    self.assertTrue(explication)
                    self.assertGreaterEqual(len(choix), 3)
                    self.assertEqual(sum(ok for _, ok in choix), 1)

    def test_javascript_blocks_are_colored_and_escaped(self):
        html = lecon_html("```javascript\nconst x = \"<b>\";\nconsole.log(x);\n```")
        self.assertIn('<pre class="lecon-code lecon-javascript">', html)
        self.assertIn('<span class="kd">const</span>', html)
        self.assertNotIn("<b>", html)

    @unittest.skipUnless(shutil.which("node"), "Node.js n'est pas installé")
    def test_solutions_give_expected_output_and_starters_do_not(self):
        exercices = [l for c in SUITE for l in c["lecons"] if l[0] == "code" and l[5] == "javascript"]
        self.assertEqual(len(exercices), 9)
        for _, titre, consigne, depart, attendu, langage in exercices:
            with self.subTest(exercice=titre):
                self.assertEqual(executer(SOLUTIONS[titre]), attendu)  # l'exercice a une solution qui marche
                obtenu = executer(depart)
                self.assertNotIn("ERREUR", obtenu)                     # le code de départ tourne…
                self.assertNotEqual(obtenu, attendu)                   # … mais n'est pas déjà la réponse

    @unittest.skipUnless(shutil.which("node"), "Node.js n'est pas installé")
    def test_runner_formats_like_the_site(self):
        self.assertEqual(executer('console.log([1, "a"], {n: 2}, 3, "x")'), json.dumps([1, "a"], separators=(",", ":"))
                         + ' {"n":2} 3 x')

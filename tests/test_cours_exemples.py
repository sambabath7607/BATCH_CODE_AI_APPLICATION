"""Contenu des cours : chaque exemple ```python s'exécute sans erreur, les résultats annoncés sont exacts,
et l'affichage des leçons colore le code (filtre lecon_html)."""
import builtins
import contextlib
import io
from unittest import mock

from django.test import SimpleTestCase

from accounts.management.commands._cours_python_debut import MODULES as DEBUT
from accounts.management.commands._cours_python_poo import MODULES as POO
from accounts.management.commands._cours_python_suite import MODULES as SUITE_1
from accounts.management.commands._cours_python_suite2 import MODULES as SUITE_2
from learning.templatetags.lecon import blocs, lecon_html

TOUS = DEBUT + SUITE_1 + SUITE_2 + POO


def lecons_texte():
    for module in TOUS:
        for lecon in module["lecons"]:
            if lecon[0] == "texte":
                yield module["titre"], lecon[1], lecon[2]


def executer(code):
    sortie = io.StringIO()
    with contextlib.redirect_stdout(sortie), mock.patch.object(builtins, "input", return_value="5"):
        exec(code, {})
    return "\n".join(l.rstrip() for l in sortie.getvalue().rstrip("\n").split("\n"))


class ContenuDesCoursTests(SimpleTestCase):
    def test_every_python_example_runs(self):
        total = 0
        for chapitre, titre, contenu in lecons_texte():
            for genre, code in blocs(contenu):
                if genre == "python":
                    total += 1
                    with self.subTest(chapitre=chapitre, lecon=titre, code=code[:70]):
                        executer(code)
        self.assertGreater(total, 80)

    def test_announced_results_are_exact(self):
        """Un exemple suivi de « Résultat : » puis d'un bloc tableau doit afficher exactement ce résultat."""
        verifies = 0
        for chapitre, titre, contenu in lecons_texte():
            morceaux = blocs(contenu)
            for i, (genre, code) in enumerate(morceaux[:-2]):
                suivant, apres = morceaux[i + 1], morceaux[i + 2]
                if genre == "python" and suivant[0] == "texte" and suivant[1].strip() == "Résultat :" and apres[0] == "tableau":
                    verifies += 1
                    with self.subTest(chapitre=chapitre, lecon=titre, code=code[:70]):
                        attendu = "\n".join(l.rstrip() for l in apres[1].split("\n"))
                        self.assertEqual(executer(code), attendu)
        self.assertGreater(verifies, 10)

    def test_no_unclosed_block(self):
        for chapitre, titre, contenu in lecons_texte():
            with self.subTest(chapitre=chapitre, lecon=titre):
                for genre, texte in blocs(contenu):
                    if genre == "texte":
                        self.assertNotIn("```", texte)

    def test_lecon_html_colors_code_and_escapes_text(self):
        html = lecon_html("Texte <b>gras</b>\n```python\nprint('ok')\n```\n```tableau\na   b\n```")
        self.assertIn("&lt;b&gt;", html)                        # le texte est échappé
        self.assertIn('<pre class="lecon-code lecon-python">', html)
        self.assertIn('<span class="nb">print</span>', html)     # le code est coloré par Pygments
        self.assertIn('<pre class="lecon-code lecon-tableau">a   b</pre>', html)

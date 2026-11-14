from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.management.commands._cours_js_1 import MODULES as PARTIE_BASES
from accounts.management.commands._cours_js_2 import MODULES as PARTIE_PAGE
from accounts.management.commands._cours_js_pratique import DEVOIRS
from accounts.management.commands._cours_js_quiz import QUIZ
from accounts.management.commands.seed_cours_python import _add_suite
from accounts.models import User
from courses.models import Category, Course, Lesson

assert len(QUIZ) == len(PARTIE_BASES + PARTIE_PAGE), "un quiz par chapitre"
# Chaque chapitre : ses leçons, ses exercices, puis son quiz (« Quiz : Les boucles ») et, s'il y en a un, son devoir.
SUITE = [
    dict(chapitre, quiz=QUIZ[i], titre_quiz="Quiz : " + chapitre["titre"].split(" · ", 1)[-1],
         **({"devoir": DEVOIRS[i]} if i in DEVOIRS else {}))
    for i, chapitre in enumerate(PARTIE_BASES + PARTIE_PAGE)
]
TITLE = "JavaScript : les bases · Cours complet de JavaScript"
SUBTITLE = "Des instructions de base aux pages interactives : variables, conditions, boucles, fonctions, DOM et événements"
DESCRIPTION = ("La formation JavaScript pour débutants, sur le même modèle que le cours de Python : chaque notion suit le "
               "plan définition, syntaxe, exemples. Les instructions de base (console.log, variables et types, "
               "opérateurs, conditions, boucles, fonctions, tableaux, objets), puis JavaScript dans la page (le DOM et "
               "les événements), et le JavaScript moderne (asynchrone, fetch et API, localStorage, classes et modules). "
               "Des exercices à la fin de chaque chapitre, des exercices de code corrigés automatiquement, un quiz par "
               "chapitre, et des devoirs corrigés par le professeur pour construire une application de liste de tâches. "
               "Prérequis conseillé : la formation HTML et CSS.")


class Command(BaseCommand):
    help = ("Crée la formation JavaScript (gratuite) pour débutants. "
            "Rejouable : si la formation existe, seuls les chapitres manquants sont ajoutés.")

    def add_arguments(self, parser):
        parser.add_argument("--owner", help="Nom d'utilisateur du propriétaire (par défaut : le premier super-utilisateur)")
        parser.add_argument("--reinitialiser", action="store_true",
                            help="Recrée tous les chapitres avec le contenu actuel. Attention : la progression des élèves "
                                 "dans cette formation est supprimée (les inscriptions restent).")

    @transaction.atomic
    def handle(self, *args, **options):
        course = Course.objects.filter(title=TITLE).first()
        if course is None:
            if options["owner"]:
                owner = User.objects.get(username=options["owner"])
            else:
                owner = User.objects.filter(is_superuser=True).order_by("pk").first()
            if owner is None:
                self.stderr.write("Aucun super-utilisateur : créez-en un (python manage.py createsuperuser) ou passez --owner.")
                return
            course = Course.objects.create(
                instructor=owner, title=TITLE, subtitle=SUBTITLE, description=DESCRIPTION,
                category=Category.objects.get_or_create(name="Programmation")[0], level=Course.Level.BEGINNER, price=0,
            )
        elif options["reinitialiser"]:
            supprimes = course.modules.count()
            course.modules.all().delete()
            self.stdout.write(f"{supprimes} chapitre(s) supprimé(s) pour être recréés.")
        added = _add_suite(course, SUITE)
        if not course.is_published:
            course.is_published = True
            course.review_status = Course.Review.APPROVED
            course.save(update_fields=["is_published", "review_status"])
        lessons = Lesson.objects.filter(module__course=course)
        self.stdout.write(self.style.SUCCESS(
            f"Formation « {TITLE} » : {added} chapitre(s) ajouté(s). "
            f"Total : {course.modules.count()} chapitres, {lessons.count()} leçons dont "
            f"{lessons.filter(kind=Lesson.Kind.QUIZ).count()} quiz, {lessons.filter(kind=Lesson.Kind.CODE).count()} exercices "
            f"et {lessons.filter(kind=Lesson.Kind.ASSIGNMENT).count()} devoirs."
        ))

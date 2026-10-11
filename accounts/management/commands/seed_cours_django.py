from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.management.commands._cours_django_1 import MODULES as PARTIE_1
from accounts.management.commands._cours_django_2 import MODULES as PARTIE_2
from accounts.management.commands._cours_django_pratique import DEVOIRS, EXERCICES
from accounts.management.commands._cours_django_quiz import QUIZ
from accounts.management.commands.seed_cours_python import _add_suite
from accounts.models import User
from courses.models import Category, Course, Lesson

assert len(QUIZ) == len(PARTIE_1 + PARTIE_2), "un quiz par chapitre"
# Chaque chapitre : ses leçons, ses exercices, puis son quiz (« Quiz : Les formulaires… ») et, s'il y en a un, son devoir.
SUITE = [
    dict(chapitre, lecons=chapitre["lecons"] + EXERCICES.get(i, []), quiz=QUIZ[i],
         titre_quiz="Quiz : " + chapitre["titre"].split(" · ", 1)[-1], **({"devoir": DEVOIRS[i]} if i in DEVOIRS else {}))
    for i, chapitre in enumerate(PARTIE_1 + PARTIE_2)
]
TITLE = "Django : du projet à l'authentification"
SUBTITLE = "Formulaires, vues basées sur les classes, QuerySet et authentification"
DESCRIPTION = ("La formation Django, tirée de la présentation du cours : mise en place du projet (environnement virtuel, "
               "pip, startproject, runserver), vues, templates et applications, formulaires HTML, forms.Form et ModelForm, "
               "champs, widgets et validateurs, vues basées sur les classes (View, TemplateView, ListView, CreateView, "
               "DetailView, UpdateView, DeleteView, FormView), l'ORM et le QuerySet (F et Q), puis l'authentification : "
               "connexion, déconnexion, mots de passe et inscription. Un quiz à la fin de chaque chapitre, des exercices "
               "de code, et des devoirs corrigés par le professeur pour construire un blog complet. "
               "Prérequis : les bases de Python.")


class Command(BaseCommand):
    help = ("Crée la formation Django (gratuite) tirée de la présentation du cours. "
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
                category=Category.objects.get_or_create(name="Programmation")[0], level=Course.Level.INTERMEDIATE, price=0,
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

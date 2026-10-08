from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.management.commands._cours_python_poo import MODULES
from accounts.management.commands.seed_cours_python import _add_suite
from accounts.models import User
from courses.models import Category, Course, Lesson

TITLE = "La programmation orientée objet (POO) en Python"


class Command(BaseCommand):
    help = ("Crée la formation POO (gratuite) : les 5 piliers, un chapitre par pilier, avec exercices, quiz et un devoir. "
            "Rejouable : si la formation existe, seuls les chapitres manquants sont ajoutés.")

    def add_arguments(self, parser):
        parser.add_argument("--owner", help="Nom d'utilisateur du propriétaire (par défaut : le premier super-utilisateur)")
        parser.add_argument("--reinitialiser", action="store_true",
                            help="Recrée tous les chapitres avec le contenu actuel. Attention : la progression, "
                                 "les quiz et les devoirs des élèves dans cette formation sont supprimés (les inscriptions restent).")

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
                instructor=owner, title=TITLE, subtitle="Les 5 piliers : classes et objets, héritage, encapsulation, polymorphisme, abstraction",
                category=Category.objects.get_or_create(name="Programmation")[0], level=Course.Level.INTERMEDIATE, price=0,
                description="Apprenez la programmation orientée objet en Python, pilier par pilier : les classes et les objets "
                            "(__init__, self, attributs), l'héritage, l'encapsulation, le polymorphisme et l'abstraction. "
                            "Un exercice de code et un quiz par pilier, et un devoir final. "
                            "Prérequis : les bases de Python (variables, conditions, boucles, fonctions).",
            )
        elif options["reinitialiser"]:
            supprimes = course.modules.count()
            course.modules.all().delete()
            self.stdout.write(f"{supprimes} chapitre(s) supprimé(s) pour être recréés.")
        added = _add_suite(course, MODULES)
        first = Lesson.objects.filter(module__course=course).order_by("module__order", "order").first()
        if first and not first.is_preview:
            first.is_preview = True  # « Les 5 piliers de la POO » en aperçu gratuit
            first.save(update_fields=["is_preview"])
        if not course.is_published:
            course.is_published = True
            course.review_status = Course.Review.APPROVED
            course.save(update_fields=["is_published", "review_status"])
        lessons = Lesson.objects.filter(module__course=course)
        self.stdout.write(self.style.SUCCESS(
            f"Formation « {TITLE} » : {added} chapitre(s) ajouté(s). Total : {course.modules.count()} chapitres, "
            f"{lessons.count()} leçons dont {lessons.filter(kind=Lesson.Kind.QUIZ).count()} quiz, "
            f"{lessons.filter(kind=Lesson.Kind.CODE).count()} exercices et "
            f"{lessons.filter(kind=Lesson.Kind.ASSIGNMENT).count()} devoir(s)."
        ))

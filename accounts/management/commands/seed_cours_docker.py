from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.management.commands._cours_docker_1 import MODULES as PARTIE_1
from accounts.management.commands._cours_docker_2 import MODULES as PARTIE_2
from accounts.management.commands._cours_docker_pratique import DEVOIRS
from accounts.management.commands._cours_docker_quiz import QUIZ
from accounts.management.commands.seed_cours_python import _add_suite
from accounts.models import User
from courses.models import Category, Course, Lesson

assert len(QUIZ) == len(PARTIE_1 + PARTIE_2), "un quiz par chapitre"
# Chaque chapitre : ses leçons et exercices, puis son quiz (« Quiz : Les images ») et, s'il y en a un, son devoir.
SUITE = [
    dict(chapitre, quiz=QUIZ[i], titre_quiz="Quiz : " + chapitre["titre"].split(" · ", 1)[-1],
         **({"devoir": DEVOIRS[i]} if i in DEVOIRS else {}))
    for i, chapitre in enumerate(PARTIE_1 + PARTIE_2)
]
TITLE = "Docker : des premiers conteneurs à la mise en ligne"
SUBTITLE = "Conteneurs, images, Dockerfile, volumes, réseaux et Docker Compose, jusqu'au déploiement sur un serveur"
DESCRIPTION = ("La formation pour faire tourner vos applications partout de la même façon. "
               "Conteneurs et images, écrire un Dockerfile, mettre une application Django dans un conteneur, "
               "garder ses données avec les volumes, relier des conteneurs avec les réseaux, décrire toute "
               "l'application avec Docker Compose, puis les bonnes pratiques de sécurité et la mise en ligne sur un serveur. "
               "Chaque notion suit le même plan : définition, syntaxe, exemples. Un quiz par chapitre, et des devoirs "
               "corrigés par le professeur pour mettre votre propre application en production.")


class Command(BaseCommand):
    help = ("Crée la formation Docker (gratuite). "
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
                category=Category.objects.get_or_create(name="DevOps")[0], level=Course.Level.BEGINNER, price=0,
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

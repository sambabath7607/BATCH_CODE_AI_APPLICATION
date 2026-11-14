from django.core.management.base import BaseCommand

from cohortes import services
from cohortes.models import SessionFormation


class Command(BaseCommand):
    help = ("Clôture les sessions dont la date limite est passée (et prévient l'administrateur), et passe à la personne "
            "suivante de la liste d'attente quand une offre de 48 heures n'a pas été utilisée. À lancer chaque jour (cron).")

    def handle(self, *args, **options):
        for session in SessionFormation.objects.filter(publiee=True):
            services.entretien(session)
        self.stdout.write(self.style.SUCCESS("Sessions vérifiées."))

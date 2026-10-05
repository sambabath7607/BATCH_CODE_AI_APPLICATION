from django.core.management.base import BaseCommand

from live.services import send_reminders


class Command(BaseCommand):
    help = "Rappelle les inscrits des séances en direct qui commencent dans l'heure (à planifier toutes les 10 minutes)."

    def handle(self, *args, **options):
        self.stdout.write(f"{send_reminders()} rappel(s) envoyé(s).")

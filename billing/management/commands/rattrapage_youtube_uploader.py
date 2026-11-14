"""Rattrapage du pont YouTube Uploader (O4) : renvoie au service l'état de tous les abonnements YouTube Uploader.

Lancé chaque jour par Celery Beat (billing.tasks.sync_youtube_bridges) ; utilisable à la main :
    python manage.py rattrapage_youtube_uploader
"""
from django.core.management.base import BaseCommand

from billing.ponts import sync_all


class Command(BaseCommand):
    help = "Renvoie au service YouTube Uploader l'état (Pro / Gratuit) de chaque client."

    def handle(self, *args, **options):
        result = sync_all()
        self.stdout.write(self.style.SUCCESS(f"{result['envoyes']} état(s) envoyé(s), {result['echecs']} échec(s)."))

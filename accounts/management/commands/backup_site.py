"""Sauvegarde : données (JSON) + fichiers téléversés, dans un seul zip daté."""
import zipfile
from io import StringIO
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone


class Command(BaseCommand):
    help = "Crée une sauvegarde zip (base de données + dossier media) dans le dossier indiqué."

    def add_arguments(self, parser):
        parser.add_argument("--dir", default="backups", help="Dossier de destination (défaut : backups/)")

    def handle(self, *args, **opts):
        dest = Path(opts["dir"])
        dest.mkdir(parents=True, exist_ok=True)
        out = StringIO()
        call_command(
            "dumpdata", "--natural-foreign", "--natural-primary", "--indent", "1",
            exclude=["sessions", "contenttypes", "auth.permission", "admin.logentry"], stdout=out,
        )
        stamp = timezone.now().strftime("%Y%m%d-%H%M%S")
        target = dest / f"sauvegarde-{stamp}.zip"
        media = Path(settings.MEDIA_ROOT)
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("donnees.json", out.getvalue())
            if media.exists():
                for f in media.rglob("*"):
                    if f.is_file():
                        z.write(f, Path("media") / f.relative_to(media))
        self.stdout.write(self.style.SUCCESS(f"Sauvegarde créée : {target}"))
        self.stdout.write("Restauration : python manage.py loaddata donnees.json (extrait du zip), puis copiez media/.")

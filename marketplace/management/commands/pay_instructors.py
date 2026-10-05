"""Virements Stripe des parts de revenus échues. À planifier une fois par jour."""
from django.core.management.base import BaseCommand

from marketplace.connect import pay_instructors


class Command(BaseCommand):
    help = "Vire aux professeurs (Stripe Connect) les parts des ventes dont le délai de remboursement est passé."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Affiche ce qui serait viré sans rien envoyer.")

    def handle(self, *args, **opts):
        count, total = pay_instructors(dry_run=opts["dry_run"])
        verb = "à virer" if opts["dry_run"] else "virés"
        self.stdout.write(self.style.SUCCESS(f"{count} virement(s) {verb}, total {total} $."))

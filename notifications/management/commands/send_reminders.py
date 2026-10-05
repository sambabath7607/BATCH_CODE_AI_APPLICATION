from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db.models import Max
from django.utils import timezone

from learning.models import Enrollment
from learning.services import next_lesson
from notifications.models import Notification
from notifications.services import Msg, notify


class Command(BaseCommand):
    help = "Rappelle aux étudiants inactifs depuis N jours de reprendre un cours non terminé."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=7)

    def handle(self, *args, **options):
        limit = timezone.now() - timedelta(days=options["days"])
        sent = 0
        enrollments = (
            Enrollment.objects.filter(completed_at__isnull=True)
            .select_related("user", "course")
            .annotate(last=Max("progress__last_seen_at"))
        )
        for enrollment in enrollments:
            last_activity = enrollment.last or enrollment.enrolled_at
            if last_activity > limit:
                continue
            # un seul rappel par période pour un même cours
            if Notification.objects.filter(
                user=enrollment.user, kind=Notification.Kind.REMINDER,
                title__endswith=enrollment.course.title, created_at__gt=limit,
            ).exists():
                continue
            lesson = next_lesson(enrollment)
            url = f"/apprendre/{enrollment.course.slug}/" if lesson else "/mes-cours/"
            notify(
                enrollment.user,
                Msg("Reprenez votre cours : %(title)s", title=enrollment.course.title),
                Msg("Quelques minutes aujourd'hui suffisent pour avancer."),
                url=url,
                kind=Notification.Kind.REMINDER,
                email=True,
            )
            sent += 1
        self.stdout.write(self.style.SUCCESS(f"{sent} rappel(s) envoyé(s)."))

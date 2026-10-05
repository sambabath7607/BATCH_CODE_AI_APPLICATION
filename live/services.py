from django.utils.translation import gettext
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from courses.access import can_teach_course
from learning.models import Enrollment
from notifications.services import Msg, notify

from .models import LiveBooking, LiveSession


class LiveError(ValueError):
    """Message destiné à l'utilisateur."""


def can_attend(user, session):
    """L'étudiant est inscrit à la formation et a choisi le professeur de la séance."""
    if not user.is_authenticated or user.pk == session.teacher_id:
        return False
    enrollment = Enrollment.objects.filter(user=user, course=session.course).first()
    if enrollment is None:
        return False
    return (enrollment.teacher_id or session.course.instructor_id) == session.teacher_id


def create_session(teacher, course, kind, title, description, starts_at, duration, capacity=None, will_record=False):
    if not can_teach_course(teacher, course):
        raise LiveError(gettext("Vous n'enseignez pas cette formation."))
    title = (title or "").strip()
    if not title:
        raise LiveError(gettext("Donnez un titre à la séance."))
    if starts_at <= timezone.now():
        raise LiveError(gettext("La date doit être dans le futur."))
    if not 15 <= duration <= 240:
        raise LiveError(gettext("La durée doit être entre 15 et 240 minutes."))
    if capacity is not None and capacity < 1:
        raise LiveError(gettext("La capacité doit être d'au moins 1."))
    session = LiveSession.objects.create(
        course=course, teacher=teacher, kind=kind, title=title[:140], description=description[:1000],
        starts_at=starts_at, duration_minutes=duration, capacity=capacity, will_record=will_record,
    )
    students = Enrollment.objects.filter(course=course)
    if teacher.pk == course.instructor_id:
        students = students.filter(Q(teacher=teacher) | Q(teacher__isnull=True))
    else:
        students = students.filter(teacher=teacher)
    for enrollment in students.select_related("user"):
        notify(enrollment.user, Msg("Nouvelle séance : %(title)s", title=title[:80]), f"{course.title} · {starts_at:%d/%m %H:%M}", url="/seances/")
    return session


@transaction.atomic
def book(user, session):
    session = LiveSession.objects.select_for_update().get(pk=session.pk)
    if session.cancelled or session.ends_at < timezone.now():
        raise LiveError(gettext("Cette séance n'est plus disponible."))
    if not can_attend(user, session):
        raise LiveError(gettext("Cette séance est réservée aux étudiants de ce professeur."))
    if session.bookings.filter(user=user).exists():
        raise LiveError(gettext("Vous êtes déjà inscrit."))
    if session.seats_left() == 0:
        raise LiveError(gettext("Cette séance est complète."))
    LiveBooking.objects.create(session=session, user=user)
    notify(session.teacher, Msg("Inscription : %(user)s", user=user.username), session.title, url="/seances/")
    return session


def unbook(user, session):
    LiveBooking.objects.filter(session=session, user=user).delete()


def cancel(session):
    session.cancelled = True
    session.save(update_fields=["cancelled"])
    for booking in session.bookings.select_related("user"):
        notify(booking.user, Msg("Séance annulée : %(title)s", title=session.title), f"{session.starts_at:%d/%m %H:%M}", url="/seances/", email=True)


def can_join(user, session):
    if user.pk == session.teacher_id:
        return True
    return session.bookings.filter(user=user).exists()


def room_url(session, user):
    name = f"BatchCodeIA-{session.room}"
    display = (user.get_full_name() or user.username).replace('"', "")
    return f"https://{settings.JITSI_DOMAIN}/{name}#userInfo.displayName=\"{display}\"&config.prejoinPageEnabled=false"


def send_reminders(now=None):
    """À lancer toutes les 10 minutes : prévient les inscrits des séances qui commencent dans l'heure."""
    now = now or timezone.now()
    due = LiveSession.objects.filter(cancelled=False, reminded=False, starts_at__gt=now, starts_at__lte=now + timedelta(hours=1))
    count = 0
    for session in due.prefetch_related("bookings__user"):
        for booking in session.bookings.all():
            notify(booking.user, Msg("Séance dans moins d'une heure : %(title)s", title=session.title), f"{session.starts_at:%H:%M}",
                   url=f"/seances/{session.pk}/", email=True)
            count += 1
        notify(session.teacher, Msg("Votre séance commence bientôt : %(title)s", title=session.title), "", url=f"/seances/{session.pk}/")
        session.reminded = True
        session.save(update_fields=["reminded"])
    return count


# ------------------------------------------------------------------ enregistrements

def set_recording(teacher, session, upload=None, url=""):
    """Le professeur de la séance ajoute l'enregistrement (fichier vidéo ou lien) ; les participants sont prévenus."""
    from django.core.exceptions import ValidationError
    from django.core.validators import URLValidator

    from courses.video import validate_video

    if teacher.pk != session.teacher_id:
        raise LiveError(gettext("Seul le professeur de la séance peut ajouter l'enregistrement."))
    if session.starts_at > timezone.now():
        raise LiveError(gettext("La séance n'a pas encore eu lieu."))
    url = (url or "").strip()
    if bool(upload) == bool(url):
        raise LiveError(gettext("Choisissez un fichier vidéo ou un lien, pas les deux."))
    if upload:
        try:
            validate_video(upload)
        except ValidationError as exc:
            raise LiveError(exc.messages[0]) from exc
    else:
        try:
            if not url.startswith("https://"):
                raise ValidationError("")
            URLValidator(schemes=["https"])(url)
        except ValidationError as exc:
            raise LiveError(gettext("Lien invalide : il doit commencer par https://.")) from exc
    first = not session.has_recording
    if session.recording_file:
        session.recording_file.delete(save=False)
    session.recording_file = upload or ""
    session.recording_url = "" if upload else url
    session.recording_added_at = timezone.now()
    session.save(update_fields=["recording_file", "recording_url", "recording_added_at"])
    if first:
        for booking in session.bookings.select_related("user"):
            notify(booking.user, Msg("Enregistrement disponible : %(title)s", title=session.title),
                   Msg("Vous pouvez revoir la séance quand vous voulez."), url=f"/seances/{session.pk}/")
    return session


def remove_recording(teacher, session):
    if teacher.pk != session.teacher_id:
        raise LiveError(gettext("Seul le professeur de la séance peut supprimer l'enregistrement."))
    if session.recording_file:
        session.recording_file.delete(save=False)
    session.recording_file, session.recording_url, session.recording_added_at = "", "", None
    session.save(update_fields=["recording_file", "recording_url", "recording_added_at"])

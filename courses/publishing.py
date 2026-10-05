"""Publication d'un cours : règles communes à l'espace professeur et à l'API."""
from django.utils.translation import gettext
from django.conf import settings
from django.contrib.auth import get_user_model

from accounts.security import needs_verification
from notifications.services import Msg, notify

from .models import Course


def publish_course(course, user):
    """Retourne (état, message) ; état ∈ published | pending | error."""
    if needs_verification(user):
        return "error", gettext("Confirmez votre courriel avant de publier un cours.")
    if course.lesson_count == 0:
        return "error", gettext("Ajoutez au moins une leçon avant de publier le cours.")
    if (settings.COURSE_REVIEW_REQUIRED and course.review_status != Course.Review.APPROVED
            and not user.is_platform_admin):
        if course.review_status == Course.Review.PENDING:
            return "error", gettext("Votre cours est déjà en attente de validation.")
        course.review_status = Course.Review.PENDING
        course.review_note = ""
        course.save(update_fields=["review_status", "review_note"])
        for admin_user in get_user_model().objects.filter(role="admin", is_active=True):
            notify(admin_user, Msg("Cours à valider : %(title)s", title=course.title), Msg("Proposé par %(user)s.", user=user.username),
                   url="/admin/courses/course/?review_status__exact=pending")
        return "pending", gettext("Cours envoyé pour validation. Vous serez averti de la décision.")
    course.is_published = True
    course.review_status = Course.Review.APPROVED
    course.save(update_fields=["is_published", "review_status"])
    return "published", gettext("Cours publié : il apparaît dans le catalogue.")

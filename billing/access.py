"""Accès donnés par un abonnement : Academy tout inclus, quotas IA et automatisations.

« Academy tout inclus » (plan avec grants_academy) ouvre tous les cours publiés, par le même mécanisme que
l'abonnement « Notions de base » : des inscriptions `via_membership`, expirées (progression conservée) à la fin.
"""
from django.utils import timezone

from learning.models import Enrollment

from .models import Subscription


def active_plans(user):
    if not user.is_authenticated:
        return []
    return [s.plan for s in Subscription.objects.active().filter(user=user).select_related("plan")]


def has_academy_access(user):
    return user.is_authenticated and Subscription.objects.active().filter(user=user, plan__grants_academy=True).exists()


def open_course(user, course):
    """Ouvre (ou rouvre) un cours publié pour un abonné Academy. Retourne l'inscription, ou None sans abonnement."""
    if not (course.is_published and has_academy_access(user)):
        return None
    enrollment, created = Enrollment.all_objects.get_or_create(user=user, course=course, defaults={"via_membership": True})
    if not created and enrollment.expired_at and enrollment.via_membership:
        enrollment.expired_at = None
        enrollment.save(update_fields=["expired_at"])
    return enrollment if enrollment.expired_at is None else None


def sync_academy_access(user):
    """Abonnement terminé : les cours ouverts par l'abonnement expirent, sauf ceux encore couverts
    par l'abonnement « Notions de base ». Abonnement repris : les accès reviennent."""
    from marketplace.membership import has_active_membership

    if has_academy_access(user):
        Enrollment.all_objects.filter(user=user, via_membership=True, expired_at__isnull=False).update(expired_at=None)
        return
    qs = Enrollment.objects.filter(user=user, via_membership=True)
    if has_active_membership(user):
        qs = qs.filter(course__in_subscription=False)
    qs.update(expired_at=timezone.now())


def monthly_quota(user, field):
    """Quota mensuel le plus généreux parmi les abonnements actifs (None = illimité, 0 = aucun abonnement)."""
    plans = active_plans(user)
    if not plans:
        return 0
    values = [getattr(p, field) for p in plans]
    return None if any(v is None for v in values) else max(values)

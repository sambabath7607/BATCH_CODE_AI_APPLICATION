from .models import ActivityLog


def log_activity(user, action, course=None, lesson=None, seconds=0, **metadata):
    """Enregistre une action sans jamais faire échouer la requête appelante."""
    try:
        ActivityLog.objects.create(
            user=user if getattr(user, "is_authenticated", False) else None,
            action=action,
            course=course,
            lesson=lesson,
            seconds=seconds,
            metadata=metadata,
        )
    except Exception:  # le suivi ne doit pas casser le parcours de l'utilisateur
        pass

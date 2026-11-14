"""Services communes : journal d'audit."""
import logging

logger = logging.getLogger("audit")

# Clés jamais écrites dans le journal, même si elles sont passées par erreur.
_SECRET_KEYS = {"password", "token", "secret", "api_key", "authorization", "card", "cvc"}


def _clean(data):
    return {k: ("***" if any(s in k.lower() for s in _SECRET_KEYS) else v) for k, v in (data or {}).items()}


def audit(action, actor=None, target=None, request=None, **data):
    """Écrit une entrée dans le journal d'audit (base + journaux). Ne lève jamais d'erreur."""
    from accounts.security import client_ip

    from .models import AuditLog

    try:
        entry = AuditLog.objects.create(
            actor=actor if getattr(actor, "pk", None) else None,
            action=action[:80],
            target_type=f"{target._meta.app_label}.{target._meta.model_name}" if target is not None else "",
            target_id=str(getattr(target, "pk", "") or ""),
            target_repr=str(target)[:200] if target is not None else "",
            ip=client_ip(request) if request is not None else None,
            data=_clean(data),
        )
        logger.info("%s par %s sur %s", action, getattr(actor, "pk", "-"), entry.target_repr or "-")
        return entry
    except Exception:  # le journal ne doit jamais casser l'action principale
        logger.exception("Écriture du journal d'audit impossible (%s)", action)
        return None

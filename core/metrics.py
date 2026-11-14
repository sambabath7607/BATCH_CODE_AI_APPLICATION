"""Observabilité : santé (/health/, /api/health/) et métriques (/metrics/, format Prometheus).

- /health/ : la base répond-elle ? le cache ? Code 200 si tout va bien, 503 sinon (utilisé par Docker et la surveillance).
- /metrics/ : compteurs métier et techniques. Protégé : jeton `METRICS_TOKEN` (en-tête Authorization: Bearer …)
  ou compte de l'équipe connecté. Lisible par Prometheus, Grafana Cloud, Better Stack, UptimeRobot (mot-clé)…
- Compteurs de requêtes : `MetricsMiddleware` (nombre, erreurs 5xx, durée cumulée), stockés dans le cache.
"""
import hmac
import time
from datetime import timedelta

from django.conf import settings
from django.core.cache import cache
from django.db import connection
from django.http import HttpResponse, JsonResponse
from django.utils import timezone

STARTED = time.time()
_KEYS = ("requests_total", "responses_5xx_total", "responses_4xx_total", "request_ms_total")


def check_health():
    checks = {}
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        checks["database"] = "ok"
    except Exception:  # base injoignable
        checks["database"] = "error"
    try:
        cache.set("health:ping", "1", 10)
        checks["cache"] = "ok" if cache.get("health:ping") == "1" else "error"
    except Exception:
        checks["cache"] = "error"
    checks["tasks"] = "immediate" if settings.CELERY_TASK_ALWAYS_EAGER else "celery"
    ok = checks["database"] == "ok" and checks["cache"] == "ok"
    return ok, checks


def health(request):
    ok, checks = check_health()
    return JsonResponse({"status": "ok" if ok else "error", "checks": checks, "environment": settings.DJANGO_ENV,
                         "uptime_seconds": int(time.time() - STARTED)}, status=200 if ok else 503)


class MetricsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.monotonic()
        response = self.get_response(request)
        try:
            _incr("requests_total")
            _incr("request_ms_total", int((time.monotonic() - start) * 1000))
            if response.status_code >= 500:
                _incr("responses_5xx_total")
            elif response.status_code >= 400:
                _incr("responses_4xx_total")
        except Exception:  # la mesure ne doit jamais casser la réponse
            pass
        return response


def _incr(name, amount=1):
    key = f"metrics:{name}"
    try:
        cache.incr(key, amount)
    except ValueError:
        cache.set(key, amount, None)


def _authorized(request):
    token = getattr(settings, "METRICS_TOKEN", "")
    header = request.headers.get("Authorization", "")
    if token and header.startswith("Bearer ") and hmac.compare_digest(header[7:], token):
        return True
    return request.user.is_authenticated and request.user.has_role("staff")


def collect():
    """Valeurs des métriques (dictionnaire nom → valeur)."""
    from django.contrib.auth import get_user_model
    from django.db.models import Count, Sum

    from agents.models import AIUsage
    from automation.models import AutomationExecution
    from billing.admin_views import monthly_revenue, mrr
    from billing.models import Subscription
    from solutions.models import QuoteRequest
    from support.models import SupportTicket

    now = timezone.localtime()
    start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    day = timezone.now() - timedelta(hours=24)
    values = {f"bci_{k}": cache.get(f"metrics:{k}", 0) for k in _KEYS}
    values.update({
        "bci_uptime_seconds": int(time.time() - STARTED),
        "bci_users_total": get_user_model().objects.count(),
        "bci_revenue_month_dollars": float(monthly_revenue(start, now + timedelta(days=1))),
        "bci_revenue_target_dollars": float(settings.REVENUE_MONTHLY_TARGET),
        "bci_mrr_dollars": float(mrr()),
        "bci_subscriptions_active": Subscription.objects.active().count(),
        "bci_quotes_open": QuoteRequest.objects.filter(status__in=["new", "contacted", "proposal"]).count(),
        "bci_tickets_open": SupportTicket.objects.exclude(status="closed").count(),
        "bci_ai_calls_24h": AIUsage.objects.filter(created_at__gte=day).count(),
        "bci_ai_errors_24h": AIUsage.objects.filter(created_at__gte=day, success=False).count(),
        "bci_ai_cost_24h_dollars": float(AIUsage.objects.filter(created_at__gte=day).aggregate(t=Sum("cost"))["t"] or 0),
    })
    for row in AutomationExecution.objects.filter(created_at__gte=day).values("status").annotate(n=Count("id")):
        values[f'bci_automation_executions_24h{{status="{row["status"]}"}}'] = row["n"]
    return values


def metrics(request):
    if not _authorized(request):
        return HttpResponse("Accès refusé.\n", status=403, content_type="text/plain; charset=utf-8")
    lines = [f"{name} {value}" for name, value in collect().items()]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; version=0.0.4; charset=utf-8")

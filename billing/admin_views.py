"""Tableau des revenus et analytics de la plateforme (administration, /admin/revenus/).

Source : le registre des paiements (billing.Payment), qui reçoit tout l'argent encaissé par Stripe.
Objectif : REVENUE_MONTHLY_TARGET (10 000 $ par défaut).
"""
import calendar
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncMonth
from django.shortcuts import render
from django.utils import timezone

from core.divisions import Division

from .models import Payment, Subscription, SubscriptionPlan

ZERO = Decimal("0.00")


def _month_start(dt):
    return dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def monthly_revenue(start, end):
    """Revenus nets (paiements − remboursements) entre deux dates."""
    return Payment.objects.filter(created_at__gte=start, created_at__lt=end).aggregate(t=Sum("amount"))["t"] or ZERO


def mrr():
    """Revenu mensuel récurrent : abonnements actifs ramenés au mois + abonnés « Notions de base »."""
    from marketplace.models import Membership

    total = ZERO
    for plan_price, interval, n in (Subscription.objects.active().values_list("plan__price", "plan__interval")
                                    .annotate(n=Count("id")).values_list("plan__price", "plan__interval", "n")):
        total += (plan_price / 12 if interval == SubscriptionPlan.Interval.YEAR else plan_price) * n
    total += settings.SUBSCRIPTION_PRICE * Membership.objects.filter(status__in=["active", "trialing"]).count()
    return total.quantize(Decimal("0.01"))


def revenue_context(now=None):
    from agents.models import AIUsage
    from automation.models import AutomationExecution
    from solutions.models import QuoteRequest, ServicePackage
    from solutions.services import pipeline_value
    from support.models import SupportTicket

    now = now or timezone.localtime()
    start = _month_start(now)
    next_start = (start + timedelta(days=32)).replace(day=1)
    target = settings.REVENUE_MONTHLY_TARGET
    revenue = monthly_revenue(start, next_start)
    days_in_month = calendar.monthrange(now.year, now.month)[1]
    elapsed = max(1, (now - start).days + 1)
    projection = (revenue / elapsed * days_in_month).quantize(Decimal("0.01"))
    month = Payment.objects.filter(created_at__gte=start, created_at__lt=next_start)

    by_division = {row["division"] or "": row["t"] for row in month.values("division").annotate(t=Sum("amount"))}
    divisions = [{"code": code, "name": label, "amount": by_division.get(code, ZERO)} for code, label in Division.choices]
    divisions.append({"code": "", "name": "Autre", "amount": by_division.get("", ZERO)})
    by_source = [{"name": Payment.Source(row["source"]).label, "amount": row["t"]}
                 for row in month.values("source").annotate(t=Sum("amount")).order_by("-t")]

    year_ago = _month_start(start - timedelta(days=330))
    history = list(Payment.objects.filter(created_at__gte=year_ago).annotate(m=TruncMonth("created_at")).values("m")
                   .annotate(t=Sum("amount")).order_by("m"))
    peak = max([h["t"] for h in history] + [target, Decimal("1")])
    for h in history:
        h["pct"] = int(h["t"] / peak * 100) if h["t"] > 0 else 0

    gap = max(ZERO, target - revenue)
    avg_package = ServicePackage.objects.filter(is_active=True).aggregate(a=Sum("price"), n=Count("id"))
    avg_price = (avg_package["a"] / avg_package["n"]) if avg_package["n"] else None
    since30 = now - timedelta(days=30)
    executions = AutomationExecution.objects.filter(created_at__gte=since30).aggregate(
        total=Count("id"), failed=Count("id", filter=Q(status="failed")))
    return {
        "now": now, "target": target, "revenue": revenue, "projection": projection,
        "progress": min(100, int(revenue / target * 100)) if target else 0,
        "gap": gap, "packages_needed": int((gap / avg_price).to_integral_value(rounding="ROUND_CEILING")) if avg_price and gap else 0,
        "avg_package_price": avg_price, "mrr": mrr(),
        "divisions": divisions, "sources": by_source, "history": history,
        "payments_count": month.exclude(kind=Payment.Kind.REFUND).count(),
        "refunds": -(month.filter(kind=Payment.Kind.REFUND).aggregate(t=Sum("amount"))["t"] or ZERO),
        "active_subscriptions": Subscription.objects.active().count(),
        "new_customers": month.exclude(user=None).values("user").distinct().count(),
        "quotes_open": QuoteRequest.objects.filter(status__in=["new", "contacted", "proposal"]).count(),
        "quotes_month": QuoteRequest.objects.filter(created_at__gte=start).count(),
        "quotes_won": QuoteRequest.objects.filter(status="won", created_at__gte=start).count(),
        "pipeline": pipeline_value(),
        "ai_cost": AIUsage.objects.filter(created_at__gte=since30).aggregate(t=Sum("cost"))["t"] or ZERO,
        "ai_calls": AIUsage.objects.filter(created_at__gte=since30).count(),
        "executions": executions,
        "open_tickets": SupportTicket.objects.exclude(status="closed").count(),
        "recent": Payment.objects.select_related("user").order_by("-created_at")[:10],
    }


def revenue_dashboard(request):
    """Réservé aux administrateurs (ou à l'équipe qui a le droit de voir les paiements)."""
    if not (request.user.is_platform_admin or request.user.has_perm("billing.view_payment")):
        raise PermissionDenied
    from django.contrib import admin

    context = {**admin.site.each_context(request), **revenue_context(), "title": "Revenus et analytics"}
    return render(request, "billing/revenue_dashboard.html", context)

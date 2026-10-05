from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, DecimalField, Sum, Value
from django.db.models.functions import Coalesce, TruncDate
from django.shortcuts import render
from django.utils import timezone

from accounts.models import User
from accounts.permissions import admin_required
from courses.models import Course
from learning.models import Enrollment
from marketplace.models import Order, OrderItem

from .models import ActivityLog

ZERO = Value(Decimal("0.00"), output_field=DecimalField(max_digits=10, decimal_places=2))


@admin_required
def admin_dashboard(request):
    now = timezone.now()
    since = now - timedelta(days=14)
    paid_items = OrderItem.objects.filter(order__status=Order.Status.PAID)
    money = paid_items.aggregate(
        gross=Coalesce(Sum("price"), ZERO), fees=Coalesce(Sum("platform_fee"), ZERO), payouts=Coalesce(Sum("instructor_earning"), ZERO)
    )
    users_by_role = {row["role"]: row["n"] for row in User.objects.values("role").annotate(n=Count("id"))}

    daily = {
        row["day"]: row["n"]
        for row in ActivityLog.objects.filter(created_at__gte=since)
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(n=Count("id"))
    }
    days = [(since + timedelta(days=i + 1)).date() for i in range(14)]
    series = [{"day": d, "n": daily.get(d, 0)} for d in days]
    peak = max((s["n"] for s in series), default=0) or 1
    for s in series:
        s["pct"] = int(100 * s["n"] / peak)

    top_courses = (
        Course.objects.annotate(n=Count("enrollments"), revenue=Coalesce(Sum("order_items__price"), ZERO))
        .filter(n__gt=0)
        .order_by("-n")[:5]
    )
    return render(
        request,
        "analytics/admin_dashboard.html",
        {
            "users_by_role": users_by_role,
            "total_users": sum(users_by_role.values()),
            "courses_published": Course.objects.filter(is_published=True).count(),
            "courses_draft": Course.objects.filter(is_published=False).count(),
            "enrollments": Enrollment.objects.count(),
            "completions": Enrollment.objects.filter(completed_at__isnull=False).count(),
            "orders_pending": Order.objects.filter(status=Order.Status.PENDING).count(),
            "money": money,
            "series": series,
            "top_courses": top_courses,
            "recent": ActivityLog.objects.select_related("user", "course")[:15],
        },
    )

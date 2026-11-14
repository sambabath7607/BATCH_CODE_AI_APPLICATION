"""Données des espaces utilisateur (/dashboard/) et client (/client/), en un nombre fixe de requêtes."""
from django.contrib.contenttypes.models import ContentType

from agents.models import AIConversation
from agents.services import usage_summary
from automation.models import AutomationExecution, Workflow
from billing.models import Invoice, Order, Payment, Subscription
from catalog.models import Product
from learning.models import Enrollment
from marketplace.models import Membership
from marketplace.models import Order as AcademyOrder
from solutions.models import ServicePackage
from support.models import SupportTicket


def subscriptions(user):
    subs = list(Subscription.objects.filter(user=user).select_related("plan__product").order_by("-started_at"))
    membership = Membership.objects.filter(user=user).first()
    return subs, membership


def orders(user):
    """Commandes de la plateforme et achats de formations, du plus récent au plus ancien."""
    platform = [{"kind": "platform", "number": o.number, "date": o.created_at, "total": o.total, "status": o.get_status_display(),
                 "paid": o.status == Order.Status.PAID, "items": [i.description for i in o.items.all()], "object": o}
                for o in Order.objects.filter(user=user).prefetch_related("items")]
    academy = [{"kind": "academy", "number": o.number, "date": o.created_at, "total": o.total, "status": o.get_status_display(),
                "paid": o.status == AcademyOrder.Status.PAID, "items": [i.course.title for i in o.items.all()], "object": o}
               for o in AcademyOrder.objects.filter(user=user).prefetch_related("items__course")]
    return sorted(platform + academy, key=lambda row: row["date"], reverse=True)


def payments(user):
    return Payment.objects.filter(user=user).select_related("invoice").order_by("-created_at")


def invoices(user):
    return Invoice.objects.filter(user=user).select_related("payment").order_by("-issued_at")


def client_products(user):
    """Ce que le client utilise : produits de ses abonnements, logiciels et forfaits achetés, agents IA utilisés."""
    subs = Subscription.objects.active().filter(user=user).select_related("plan__product")
    products = {s.plan.product for s in subs if s.plan.product_id}
    paid_items = list(Order.objects.filter(user=user, status=Order.Status.PAID).values_list("items__content_type", "items__object_id"))
    product_ct = ContentType.objects.get_for_model(Product)
    package_ct = ContentType.objects.get_for_model(ServicePackage)
    products |= set(Product.objects.filter(pk__in=[oid for ct, oid in paid_items if ct == product_ct.pk]))
    packages = list(ServicePackage.objects.filter(pk__in=[oid for ct, oid in paid_items if ct == package_ct.pk]))
    agents = {c.agent for c in AIConversation.objects.filter(user=user).select_related("agent")}
    return sorted(products, key=lambda p: p.name), packages, sorted(agents, key=lambda a: a.name)


def overview(user):
    subs, membership = subscriptions(user)
    active_subs = [s for s in subs if s.is_active]
    from academy.services import progress_overview
    from courses.models import Lesson
    from learning.models import Submission

    progress_rows, progress = progress_overview(user)
    submitted = Submission.objects.filter(enrollment__user=user)
    course_ids = [r["course"].pk for r in progress_rows]
    projects_todo = (Lesson.objects.filter(module__course_id__in=course_ids, kind=Lesson.Kind.ASSIGNMENT)
                     .exclude(pk__in=submitted.values("lesson_id")).count())
    return {
        "progress": progress,
        "progress_rows": sorted(progress_rows, key=lambda r: -r["percent"])[:3],
        "projects_done": submitted.count(),
        "projects_todo": projects_todo,
        "courses": len(progress_rows),
        "certificates": Enrollment.objects.filter(user=user, certificate_code__isnull=False).count(),
        "active_subscriptions": len(active_subs) + (1 if membership and membership.is_active else 0),
        "subscriptions": active_subs[:3],
        "membership": membership,
        "orders": orders(user)[:5],
        "invoices": invoices(user)[:5],
        "open_tickets": SupportTicket.objects.filter(user=user).exclude(status=SupportTicket.Status.CLOSED).count(),
        "tickets": SupportTicket.objects.filter(user=user)[:3],
        "conversations": AIConversation.objects.filter(user=user).select_related("agent")[:5],
        "ai_usage": usage_summary(user, days=30),
        "workflows": Workflow.objects.filter(owner=user).count(),
        "executions": AutomationExecution.objects.filter(workflow__owner=user).select_related("workflow")[:5],
        "total_paid": sum((p.net_amount for p in Payment.objects.filter(user=user).exclude(kind=Payment.Kind.REFUND)), start=0),
    }

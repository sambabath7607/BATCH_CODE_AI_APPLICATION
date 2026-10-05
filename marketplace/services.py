"""Commandes, commission de la plateforme et paiement Stripe."""
from django.utils.translation import gettext
from decimal import ROUND_HALF_UP, Decimal

import stripe
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from analytics.logging import log_activity
from analytics.models import ActivityLog
from learning.models import Enrollment
from notifications.models import Notification
from notifications.services import Msg, notify

from .models import Coupon, InstallmentPlan, Order, OrderItem, OrderItemShare, RefundRequest

CENT = Decimal("0.01")


class PaymentNotConfigured(Exception):
    pass


def split_price(price):
    """Répartit un prix entre la plateforme (commission) et le professeur."""
    price = Decimal(price)
    fee = (price * settings.PLATFORM_COMMISSION_PERCENT / 100).quantize(CENT, rounding=ROUND_HALF_UP)
    return fee, price - fee


def _allocate(total, weights):
    """Répartit `total` proportionnellement aux poids, au cent près (le reste va au dernier)."""
    weights = [Decimal(w) for w in weights]
    base = sum(weights)
    if base <= 0 or total <= 0:
        return [Decimal("0.00")] * len(weights)
    parts, used = [], Decimal("0.00")
    for i, w in enumerate(weights):
        part = total - used if i == len(weights) - 1 else (total * w / base).quantize(CENT, rounding=ROUND_HALF_UP)
        parts.append(part)
        used += part
    return parts


def compute_tax(net_total):
    detail, total = {}, Decimal("0.00")
    for name, rate in settings.TAX_RATES:
        amount = (net_total * rate / 100).quantize(CENT, rounding=ROUND_HALF_UP)
        detail[f"{name} ({rate.normalize():f} %)"] = str(amount)
        total += amount
    return total, detail


def price_courses(courses, coupon=None, path=None):
    """Calcule lignes, rabais et taxes sans rien enregistrer. Retourne un dict."""
    lists = [Decimal(str(c.price)) for c in courses]
    nets = list(lists)
    path_discount = Decimal("0.00")
    if path is not None:
        full = path.list_total()
        bundle = path.bundle_price()
        if full > 0 and bundle < full:
            subtotal = sum(lists, Decimal("0.00"))
            # Lot proportionnel si l'étudiant possède déjà certains cours du parcours.
            target = (bundle * subtotal / full).quantize(CENT, rounding=ROUND_HALF_UP)
            path_discount = subtotal - target
            nets = [n - d for n, d in zip(nets, _allocate(path_discount, lists))]
    coupon_discount = Decimal("0.00")
    if coupon is not None:
        eligible = [Decimal(n) if (not coupon.course_id or c.pk == coupon.course_id) else Decimal("0.00")
                    for n, c in zip(nets, courses)]
        base = sum(eligible, Decimal("0.00"))
        if coupon.percent_off:
            coupon_discount = (base * coupon.percent_off / 100).quantize(CENT, rounding=ROUND_HALF_UP)
        else:
            coupon_discount = min(coupon.amount_off, base)
        nets = [n - d for n, d in zip(nets, _allocate(coupon_discount, eligible))]
    net_total = sum(nets, Decimal("0.00"))
    tax, detail = compute_tax(net_total)
    return {
        "lists": lists, "nets": nets, "subtotal": sum(lists, Decimal("0.00")),
        "discount": path_discount + coupon_discount, "net_total": net_total,
        "tax": tax, "tax_detail": detail, "total": net_total + tax,
    }


class TeacherRequired(ValueError):
    """Aucun professeur valide n'a été choisi pour une formation payante."""


def resolve_teacher(course, teacher_id=None):
    """Professeur choisi par l'étudiant parmi ceux disponibles. Un seul disponible = choisi d'office."""
    from courses.models import course_teachers

    available = course_teachers(course)
    if not available:
        raise TeacherRequired(gettext("Aucun professeur n'est disponible pour « %(title)s » pour le moment.") % {"title": course.title})
    if teacher_id in (None, ""):
        if len(available) == 1:
            return available[0]
        raise TeacherRequired(gettext("Choisissez votre professeur pour « %(title)s ».") % {"title": course.title})
    for user in available:
        if str(user.pk) == str(teacher_id):
            return user
    raise TeacherRequired(gettext("Ce professeur n'est pas disponible pour « %(title)s ».") % {"title": course.title})


@transaction.atomic
def create_order(user, courses, coupon=None, path=None, teachers=None, installments=None):
    """Crée une commande en attente. Les cours déjà possédés ou propres au professeur sont écartés."""
    owned = set(Enrollment.objects.filter(user=user).values_list("course_id", flat=True))
    buyable = [c for c in courses if c.pk not in owned and c.instructor_id != user.id and c.is_published]
    if not buyable:
        return None
    teachers = teachers or {}
    chosen = {}
    for course in buyable:
        # la formation payante exige un professeur ; une formation gratuite n'en exige pas (choix facultatif)
        if course.is_free and not teachers.get(course.pk):  # le formulaire envoie toujours le champ, parfois vide
            chosen[course.pk] = None
        else:
            chosen[course.pk] = resolve_teacher(course, teachers.get(course.pk))
    priced = price_courses(buyable, coupon, path)
    order = Order.objects.create(
        user=user, currency=settings.CURRENCY, subtotal=priced["subtotal"], discount=priced["discount"],
        tax_amount=priced["tax"], tax_detail=priced["tax_detail"], total=priced["total"],
        coupon=coupon if priced["discount"] > 0 and coupon else None, path=path,
    )
    for course, listed, net in zip(buyable, priced["lists"], priced["nets"]):
        fee, earning = split_price(net)
        teacher = chosen[course.pk]
        if teacher is None or earning <= 0:
            fee, earning = net, Decimal("0.00")
        item = OrderItem.objects.create(
            order=order, course=course, teacher=teacher, list_price=listed, price=net,
            platform_fee=fee, instructor_earning=earning,
        )
        if teacher is not None and earning > 0:
            OrderItemShare.objects.create(item=item, teacher=teacher, lessons=0, amount=earning)
    if installments:
        from .installments import installment_allowed

        if len(buyable) != 1 or path is not None or not installment_allowed(order.total, installments):
            raise ValueError(gettext("Le paiement en mensualités n'est pas disponible pour cet achat."))
        InstallmentPlan.objects.create(order=order, total_count=installments)
    return order


def fulfill_order(order):
    """Marque la commande payée et inscrit l'étudiant. Sans danger si appelée plusieurs fois."""
    with transaction.atomic():
        order = Order.objects.select_for_update().get(pk=order.pk)
        if order.status == Order.Status.PAID:
            return order
        order.status = Order.Status.PAID
        order.paid_at = timezone.now()
        order.save(update_fields=["status", "paid_at"])
        if order.coupon_id:
            Coupon.objects.filter(pk=order.coupon_id).update(used_count=F("used_count") + 1)
        items = list(order.items.select_related("course", "course__instructor").prefetch_related("shares"))
        for item in items if order.kind == Order.Kind.PURCHASE else []:
            enrollment, created = Enrollment.all_objects.get_or_create(
                user=order.user, course=item.course, defaults={"order_item": item, "teacher": item.teacher}
            )
            if not created and (enrollment.expired_at or enrollment.via_membership):
                # acheté après avoir suivi le cours par abonnement : l'accès devient définitif, la progression est gardée
                enrollment.expired_at, enrollment.via_membership = None, False
                enrollment.order_item, enrollment.teacher = item, item.teacher
                enrollment.save()
    for item in items:
        log_activity(
            order.user, ActivityLog.Action.PURCHASE, course=item.course,
            order=order.number, amount=str(item.price),
        )
        for share in item.shares.select_related("teacher"):
            notify(
                share.teacher,
                Msg("Nouvelle vente : %(title)s", title=item.course.title),
                Msg("Vous gagnez %(amount)s $ sur cette vente.", amount=share.amount),
                url="/professeur/revenus/",
                kind=Notification.Kind.SALE,
            )
    if order.kind != Order.Kind.PURCHASE:
        from .groups import on_paid

        on_paid(order)
        return order
    notify(
        order.user,
        Msg("Commande %(number)s confirmée", number=order.number),
        Msg("Vos cours sont disponibles dans « Mes cours »."),
        url="/mes-cours/",
        kind=Notification.Kind.PURCHASE,
        email=True,
    )
    return order


def _configure_stripe():
    if not settings.STRIPE_SECRET_KEY:
        raise PaymentNotConfigured(gettext("Le paiement n'est pas configuré (STRIPE_SECRET_KEY manquante)."))
    stripe.api_key = settings.STRIPE_SECRET_KEY


def create_checkout_session(order, cancel_url=None):
    """Ouvre une session Stripe Checkout pour la commande et mémorise son identifiant."""
    _configure_stripe()
    line_items = [
        {
            "quantity": 1,
            "price_data": {
                "currency": order.currency,
                "unit_amount": int((item.price * 100).to_integral_value()),
                "product_data": {"name": item.course.title},
            },
        }
        for item in order.items.select_related("course")
        if item.price > 0
    ]
    if order.tax_amount > 0:
        line_items.append({
            "quantity": 1,
            "price_data": {
                "currency": order.currency,
                "unit_amount": int((order.tax_amount * 100).to_integral_value()),
                "product_data": {"name": "Taxes (" + ", ".join(order.tax_detail) + ")"},
            },
        })
    plan = getattr(order, "installment_plan", None)
    if plan is not None:
        from .installments import checkout_line_items

        extra = {
            "mode": "subscription",
            "line_items": checkout_line_items(order),
            "subscription_data": {"metadata": {"order_id": str(order.pk)}},
        }
    else:
        extra = {"mode": "payment", "line_items": line_items}
    session = stripe.checkout.Session.create(
        client_reference_id=str(order.pk),
        customer_email=order.user.email or None,
        metadata={"order_id": str(order.pk)},
        success_url=f"{settings.SITE_URL}/achat/succes/?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{settings.SITE_URL}{cancel_url or order.items.first().course.get_absolute_url()}",
        **extra,
    )
    order.stripe_session_id = session.id
    order.save(update_fields=["stripe_session_id"])
    return session


def confirm_session(order):
    """Vérifie auprès de Stripe que la session de la commande est bien payée, puis la finalise."""
    _configure_stripe()
    plan = getattr(order, "installment_plan", None)
    session = stripe.checkout.Session.retrieve(order.stripe_session_id, expand=["invoice"] if plan else [])
    if session.payment_status == "paid" and plan is not None:
        from .installments import record_payment

        if session.get("subscription") and not plan.stripe_subscription_id:
            sub = session["subscription"]
            plan.stripe_subscription_id = sub if isinstance(sub, str) else sub.id
            plan.save(update_fields=["stripe_subscription_id"])
        invoice = session.get("invoice")
        if invoice and not isinstance(invoice, str):
            record_payment(plan, invoice["id"], invoice.get("payment_intent"), Decimal(invoice.get("amount_paid", 0)) / 100)
        return fulfill_order(order)
    if session.payment_status == "paid":
        intent = session.payment_intent
        if intent and not order.stripe_payment_intent:
            order.stripe_payment_intent = intent if isinstance(intent, str) else intent.id
            order.save(update_fields=["stripe_payment_intent"])
        return fulfill_order(order)
    return order


def construct_webhook_event(payload, signature):
    if not settings.STRIPE_WEBHOOK_SECRET:
        raise PaymentNotConfigured("STRIPE_WEBHOOK_SECRET manquante.")
    return stripe.Webhook.construct_event(payload, signature, settings.STRIPE_WEBHOOK_SECRET)


# ---------------------------------------------------------------- remboursements

def refund_eligibility(order):
    """(éligible_automatiquement, explication)."""
    from learning.services import progress_percent

    if not order.paid_at:
        return False, gettext("Commande non payée.")
    days = (timezone.now() - order.paid_at).days
    if days > settings.REFUND_WINDOW_DAYS:
        return False, gettext("Le délai de %(refund_window_days)s jours est dépassé.") % {"refund_window_days": settings.REFUND_WINDOW_DAYS}
    if order.kind != Order.Kind.PURCHASE:
        from .groups import used_count

        if used_count(order):
            return False, gettext("Des places ont déjà été activées.")
        return True, gettext("Aucune place n'a été utilisée.")
    enrollments = Enrollment.objects.filter(order_item__order=order).select_related("course")
    worst = max((progress_percent(e) for e in enrollments), default=0)
    if worst > settings.REFUND_MAX_PROGRESS:
        return False, gettext("Plus de %(refund_max_progress)s %% du cours a été suivi.") % {"refund_max_progress": settings.REFUND_MAX_PROGRESS}
    return True, gettext("Conditions de remboursement automatique remplies.")


def request_refund(order, user, reason=""):
    """Crée la demande ; l'accepte tout de suite si les conditions sont remplies. Retourne la demande."""
    if order.user_id != user.id or order.status != Order.Status.PAID or order.total <= 0:
        raise ValueError(gettext("Cette commande ne peut pas être remboursée."))
    if order.refund_requests.filter(status=RefundRequest.Status.PENDING).exists():
        raise ValueError(gettext("Une demande est déjà en cours pour cette commande."))
    req = RefundRequest.objects.create(order=order, user=user, reason=reason[:2000])
    ok, _ = refund_eligibility(order)
    if ok:
        approve_refund(req, auto=True)
    else:
        for admin_user in get_user_model().objects.filter(role="admin", is_active=True):
            notify(admin_user, Msg("Demande de remboursement %(number)s", number=order.number), reason[:140] or Msg("Sans motif."),
                   url="/admin/marketplace/refundrequest/")
    return req


def approve_refund(req, auto=False, note=""):
    """Rembourse via Stripe, révoque l'accès et annule le certificat. Sans danger si rejouée."""
    order = req.order
    with transaction.atomic():
        order = Order.objects.select_for_update().get(pk=order.pk)
        if order.status == Order.Status.REFUNDED:
            return req
        if getattr(order, "installment_plan", None) is not None:
            from .installments import cancel_and_refund

            cancel_and_refund(order)
        elif order.stripe_payment_intent:
            _configure_stripe()
            stripe.Refund.create(payment_intent=order.stripe_payment_intent, idempotency_key=f"refund-{order.pk}")
        order.status = Order.Status.REFUNDED
        order.save(update_fields=["status"])
        from .connect import reverse_transfers

        failed = reverse_transfers(order)
        enrollments = Enrollment.objects.filter(order_item__order=order)
        enrollments.delete()
        from .groups import revoke_enrollments

        revoke_enrollments(order)
        req.status = RefundRequest.Status.APPROVED
        req.auto_decided = auto
        req.admin_note = note
        req.decided_at = timezone.now()
        req.save()
    if failed:
        for admin_user in get_user_model().objects.filter(role="admin", is_active=True):
            notify(admin_user, Msg("Reprise de virement à faire : %(number)s", number=order.number),
                   Msg("Le virement au professeur n'a pas pu être annulé automatiquement : à régler dans Stripe."),
                   url="/admin/marketplace/sharetransfer/")
    notify(order.user, Msg("Remboursement de la commande %(number)s", number=order.number),
           Msg("Votre remboursement est accepté ; il apparaît sur votre carte sous quelques jours."),
           url="/commandes/", email=True)
    for item in order.items.select_related("course"):
        for share in item.shares.select_related("teacher"):
            notify(share.teacher, Msg("Remboursement : %(title)s", title=item.course.title),
                   Msg("Un étudiant a été remboursé ; la vente est retirée de vos revenus."), url="/professeur/revenus/")
    return req


def reject_refund(req, note=""):
    req.status = RefundRequest.Status.REJECTED
    req.admin_note = note
    req.decided_at = timezone.now()
    req.save()
    notify(req.user, Msg("Demande de remboursement %(number)s refusée", number=req.order.number), note or Msg("Voir nos conditions de remboursement."),
           url="/commandes/", email=True)

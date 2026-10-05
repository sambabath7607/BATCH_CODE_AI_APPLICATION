"""Cadeaux et licences d'équipe : une formation payée par quelqu'un, suivie par d'autres.

Règles : le payeur choisit le professeur (qui reçoit 80 %, la plateforme 20 %) ; chaque bénéficiaire reçoit
ensuite l'accès à la formation avec ce professeur. Rien n'est utilisable tant que la commande n'est pas payée.
"""
from django.utils.translation import gettext
from decimal import ROUND_HALF_UP, Decimal

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from learning.models import Enrollment
from notifications.i18n import user_language
from notifications.services import Msg, notify, send_localized_mail

from .models import Gift, License, LicenseSeat, Order, OrderItem, OrderItemShare
from .services import CENT, compute_tax, resolve_teacher, split_price


class GroupError(ValueError):
    """Message destiné à l'utilisateur."""


def volume_percent(seats):
    pct = 0
    for minimum, percent in settings.LICENSE_DISCOUNTS:
        if seats >= minimum:
            pct = percent
    return pct


def quote(course, seats, kind):
    """Prix d'une commande de groupe sans rien enregistrer."""
    unit = Decimal(str(course.price))
    listed = unit * seats
    pct = volume_percent(seats) if kind == Order.Kind.LICENSE else 0
    net = (listed * (100 - pct) / 100).quantize(CENT, rounding=ROUND_HALF_UP)
    tax, detail = compute_tax(net)
    return {"unit": unit, "listed": listed, "percent": pct, "net": net, "tax": tax, "tax_detail": detail,
            "total": net + tax}


def _grant(user, course, teacher):
    """Accès définitif ; reprend la progression si l'étudiant suivait déjà le cours par abonnement."""
    enrollment, created = Enrollment.all_objects.get_or_create(user=user, course=course, defaults={"teacher": teacher})
    if not created:
        if not (enrollment.expired_at or enrollment.via_membership):
            raise GroupError(gettext("Vous avez déjà accès à cette formation."))
        enrollment.expired_at, enrollment.via_membership, enrollment.teacher = None, False, teacher
        enrollment.save()
    return enrollment


@transaction.atomic
def create_group_order(buyer, course, kind, teacher_id=None, seats=1, recipient_name="", recipient_email="",
                       message="", team_name=""):
    if not course.is_published or course.is_free:
        raise GroupError(gettext("Cette formation ne peut pas être offerte ou vendue en licence."))
    if kind == Order.Kind.LICENSE:
        if not 2 <= seats <= settings.LICENSE_MAX_SEATS:
            raise GroupError(gettext("Une licence compte entre 2 et %(license_max_seats)s places.") % {"license_max_seats": settings.LICENSE_MAX_SEATS})
    else:
        seats = 1
    try:
        teacher = resolve_teacher(course, teacher_id)
    except ValueError as exc:
        raise GroupError(str(exc)) from exc
    q = quote(course, seats, kind)
    order = Order.objects.create(
        user=buyer, kind=kind, currency=settings.CURRENCY, subtotal=q["listed"], discount=q["listed"] - q["net"],
        tax_amount=q["tax"], tax_detail=q["tax_detail"], total=q["total"],
    )
    fee, earning = split_price(q["net"])
    item = OrderItem.objects.create(order=order, course=course, teacher=teacher, list_price=q["listed"],
                                    price=q["net"], platform_fee=fee, instructor_earning=earning)
    OrderItemShare.objects.create(item=item, teacher=teacher, lessons=0, amount=earning)
    if kind == Order.Kind.GIFT:
        Gift.objects.create(order=order, course=course, teacher=teacher, recipient_name=recipient_name[:100],
                            recipient_email=recipient_email, message=message[:500])
    else:
        lic = License.objects.create(order=order, owner=buyer, course=course, teacher=teacher, seats=seats,
                                     team_name=team_name[:120])
        LicenseSeat.objects.bulk_create([LicenseSeat(license=lic) for _ in range(seats)])
    return order


def on_paid(order):
    """Après paiement : prévient le payeur et, pour un cadeau avec courriel, le destinataire."""
    if order.kind == Order.Kind.GIFT:
        gift = order.gift
        url = f"/cadeau/{gift.code}/"
        notify(order.user, Msg("Votre cadeau est prêt"), Msg("Partagez le lien du cadeau avec la personne de votre choix."),
               url=f"/cadeaux/{order.pk}/", email=True)
        if gift.recipient_email:
            _mail_gift(gift, url)
    elif order.kind == Order.Kind.LICENSE:
        notify(order.user, Msg("Votre licence d'équipe est active"),
               Msg("%(seats)s places à distribuer pour « %(title)s ».", seats=order.license.seats, title=order.license.course.title),
               url=f"/equipes/{order.license.pk}/", email=True)


def _mail_gift(gift, url):
    """Courriel au destinataire du cadeau, dans la langue de la personne qui l'offre."""
    giver = gift.order.user.get_full_name() or gift.order.user.username

    def body():
        text = (gettext("%(giver)s vous offre la formation « %(title)s » sur Batch Code IA.\n\n%(message)s\n\n") % {"giver": giver, "title": gift.course.title, "message": gift.message} if gift.message else
                gettext("%(giver)s vous offre la formation « %(title)s » sur Batch Code IA.\n\n") % {"giver": giver, "title": gift.course.title})
        return text + gettext("Pour l'activer : %(link)s") % {"link": f"{settings.SITE_URL}{url}"}

    send_localized_mail(user_language(gift.order.user), [gift.recipient_email],
                        lambda: gettext("%(giver)s vous offre une formation") % {"giver": giver}, body)


def _check_usable(order):
    if order.status != Order.Status.PAID:
        raise GroupError(gettext("Ce cadeau ou cette place n'est plus valide (paiement non confirmé ou commande remboursée)."))


@transaction.atomic
def redeem_gift(user, code):
    gift = Gift.objects.select_for_update().select_related("order", "course", "teacher").filter(code=code).first()
    if gift is None:
        raise GroupError(gettext("Ce code cadeau n'existe pas."))
    _check_usable(gift.order)
    if gift.redeemed_at:
        raise GroupError(gettext("Ce cadeau a déjà été activé."))
    gift.enrollment = _grant(user, gift.course, gift.teacher)
    gift.redeemed_by, gift.redeemed_at = user, timezone.now()
    gift.save()
    notify(gift.order.user, Msg("Votre cadeau a été activé"), Msg("%(user)s a activé « %(title)s ».", user=user.username, title=gift.course.title),
           url="/commandes/")
    return gift.enrollment


@transaction.atomic
def redeem_seat(user, token):
    seat = (LicenseSeat.objects.select_for_update().select_related("license", "license__order", "license__course",
                                                                   "license__teacher").filter(token=token).first())
    if seat is None:
        raise GroupError(gettext("Cette invitation n'existe pas."))
    lic = seat.license
    _check_usable(lic.order)
    if seat.redeemed_at:
        raise GroupError(gettext("Cette place est déjà utilisée."))
    seat.enrollment = _grant(user, lic.course, lic.teacher)
    seat.user, seat.redeemed_at = user, timezone.now()
    seat.save()
    notify(lic.owner, Msg("Place activée"), Msg("%(user)s a rejoint « %(title)s ».", user=user.username, title=lic.course.title), url=f"/equipes/{lic.pk}/")
    return seat.enrollment


def invite(seat, email):
    """Associe un courriel à une place libre et envoie l'invitation."""
    if seat.redeemed_at:
        raise GroupError(gettext("Cette place est déjà utilisée."))
    _check_usable(seat.license.order)
    seat.email, seat.invited_at = email, timezone.now()
    seat.save(update_fields=["email", "invited_at"])
    owner = seat.license.owner.get_full_name() or seat.license.owner.username
    team = f" ({seat.license.team_name})" if seat.license.team_name else ""
    send_localized_mail(
        user_language(seat.license.owner), [email],
        lambda: gettext("%(owner)s vous invite à suivre une formation") % {"owner": owner},
        lambda: gettext("%(owner)s%(team)s vous invite à suivre « %(title)s » sur Batch Code IA.\n\nPour activer votre place : %(link)s") % {
            "owner": owner, "team": team, "title": seat.license.course.title,
            "link": f"{settings.SITE_URL}/invitation/{seat.token}/"})


def used_count(order):
    if order.kind == Order.Kind.GIFT:
        return int(bool(order.gift.redeemed_at))
    if order.kind == Order.Kind.LICENSE:
        return order.license.seats_list.filter(redeemed_at__isnull=False).count()
    return 0


def revoke_enrollments(order):
    """Remboursement : retire l'accès de tous ceux qui l'avaient activé."""
    if order.kind == Order.Kind.GIFT:
        ids = [order.gift.enrollment_id]
    elif order.kind == Order.Kind.LICENSE:
        ids = list(order.license.seats_list.exclude(enrollment=None).values_list("enrollment_id", flat=True))
    else:
        return
    Enrollment.all_objects.filter(pk__in=[i for i in ids if i]).delete()

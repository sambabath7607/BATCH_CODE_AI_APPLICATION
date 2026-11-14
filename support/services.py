"""Tickets de support : ouverture, réponses (client ou équipe), fermeture, notifications."""
from django.conf import settings
from django.db import transaction

from core.services import audit
from core.tasks import send_email_task
from notifications.services import Msg, notify

from .models import SupportTicket, TicketMessage


class TicketLimitReached(Exception):
    pass


def open_ticket(user, subject, body, category=SupportTicket.Category.OTHER, product=None, request=None):
    from accounts.security import rate_limited

    if rate_limited("ticket", f"user-{user.pk}"):
        raise TicketLimitReached("Trop de tickets ouverts en peu de temps. Réessayez dans une heure.")
    with transaction.atomic():
        ticket = SupportTicket.objects.create(user=user, subject=subject[:200], category=category, product=product)
        TicketMessage.objects.create(ticket=ticket, author=user, body=body[:10_000])
    if settings.SALES_EMAIL:
        send_email_task.delay(f"[Batch Code IA] Support {ticket.number} : {ticket.subject}",
                              f"{user} <{user.email}>\n{ticket.get_category_display()}\n\n{body[:3000]}\n\n{settings.SITE_URL}{ticket.get_absolute_url()}",
                              [settings.SALES_EMAIL])
    audit("support.ticket.created", actor=user, target=ticket, request=request)
    from billing.services import _emit

    _emit("support.ticket.created", {"ticket": ticket.number, "subject": ticket.subject, "category": ticket.category,
                                     "email": user.email}, user)
    return ticket


def reply(ticket, author, body):
    """Réponse : de l'équipe (le client est prévenu) ou du client (le ticket se rouvre)."""
    staff = author.has_role("staff") and author != ticket.user
    message = TicketMessage.objects.create(ticket=ticket, author=author, body=body[:10_000], is_staff_reply=staff)
    ticket.status = SupportTicket.Status.ANSWERED if staff else SupportTicket.Status.OPEN
    if staff and ticket.assigned_to_id is None:
        ticket.assigned_to = author
    ticket.save(update_fields=["status", "assigned_to", "updated_at"])
    if staff:
        notify(ticket.user, Msg("Réponse du support"), Msg("Nouvelle réponse à votre ticket %(number)s.", number=ticket.number),
               url=ticket.get_absolute_url(), email=True)
    return message


def close(ticket, actor):
    ticket.status = SupportTicket.Status.CLOSED
    ticket.save(update_fields=["status", "updated_at"])
    audit("support.ticket.closed", actor=actor, target=ticket)
    return ticket

"""Envoi des infolettres aux abonnés actifs.

• Chaque courriel contient un lien de désabonnement personnel (et l'en-tête List-Unsubscribe).
• Un abonné ne reçoit jamais deux fois la même infolettre (NewsletterDelivery, contrainte unique).
• Limite par jour (NEWSLETTER_DAILY_LIMIT, 250 par défaut) : l'offre gratuite de Brevo permet 300 courriels par jour,
  courriels automatiques du site compris. Au-delà, l'envoi s'arrête et on le reprend le lendemain (« Continuer l'envoi »).
• L'envoi tourne en arrière-plan (un fil d'exécution) : la page de l'administration répond tout de suite, même avec
  beaucoup d'abonnés, et le nombre d'envois se met à jour au fil de l'eau.
"""
import logging
import threading
from datetime import timedelta

from django.conf import settings
from django.core.mail import EmailMessage, get_connection
from django.db import IntegrityError, close_old_connections, transaction
from django.urls import reverse
from django.utils import timezone

from .models import Newsletter, NewsletterDelivery, Subscriber

logger = logging.getLogger(__name__)


def daily_limit():
    return getattr(settings, "NEWSLETTER_DAILY_LIMIT", 250)


def sent_last_24h():
    return NewsletterDelivery.objects.filter(sent_at__gte=timezone.now() - timedelta(hours=24)).count()


def remaining_today():
    return max(0, daily_limit() - sent_last_24h())


def pending_subscribers(newsletter):
    """Les abonnés actifs qui n'ont pas encore reçu cette infolettre."""
    return Subscriber.objects.filter(active=True).exclude(deliveries__newsletter=newsletter).order_by("pk")


def build_message(newsletter, email, connection=None):
    from .views import newsletter_unsubscribe_token  # évite une importation circulaire (views importe ce module)
    lien = settings.SITE_URL.rstrip("/") + reverse("pages:newsletter_unsubscribe", args=[newsletter_unsubscribe_token(email)])
    corps = (f"{newsletter.body.strip()}\n\n"
             f"—\nVous recevez ce courriel car vous êtes inscrit à l'infolettre de {settings.COMPANY_NAME}.\n"
             f"Se désabonner : {lien}\n")
    return EmailMessage(newsletter.subject, corps, settings.DEFAULT_FROM_EMAIL, [email], connection=connection,
                        headers={"List-Unsubscribe": f"<{lien}>"})


def send_test(newsletter, email):
    """Un essai à une seule adresse (celle de l'administrateur) : ne compte pas comme un envoi aux abonnés."""
    build_message(newsletter, email).send(fail_silently=False)


def send_batch(newsletter):
    """Envoie l'infolettre aux abonnés qui ne l'ont pas encore reçue, dans la limite du jour. Retourne le nombre envoyé."""
    if newsletter.started_at is None:
        Newsletter.objects.filter(pk=newsletter.pk, started_at=None).update(started_at=timezone.now())
    envoyes = 0
    connection = get_connection()
    try:
        for abonne in pending_subscribers(newsletter)[:remaining_today()]:
            try:
                with transaction.atomic():
                    livraison = NewsletterDelivery.objects.create(newsletter=newsletter, subscriber=abonne)
            except IntegrityError:  # déjà envoyé (deux envois lancés en même temps) : on passe
                continue
            try:
                build_message(newsletter, abonne.email, connection).send(fail_silently=False)
            except Exception:
                livraison.delete()  # pas envoyé : il sera repris au prochain envoi
                logger.exception("Infolettre %s : envoi impossible, arrêt (on reprendra plus tard)", newsletter.pk)
                break
            envoyes += 1
    finally:
        connection.close()
    if not pending_subscribers(newsletter).exists():
        Newsletter.objects.filter(pk=newsletter.pk, finished_at=None).update(finished_at=timezone.now())
    return envoyes


def start_sending(newsletter):
    """Lance l'envoi en arrière-plan (ou tout de suite si NEWSLETTER_SYNC, utilisé par les tests)."""
    if getattr(settings, "NEWSLETTER_SYNC", False):
        return send_batch(newsletter)

    def tache():
        try:
            send_batch(newsletter)
        finally:
            close_old_connections()

    threading.Thread(target=tache, name=f"infolettre-{newsletter.pk}", daemon=True).start()
    return None

"""La logique des sessions de formation : réserver, payer, fermer, prévenir la liste d'attente.

Le paiement réutilise Stripe Checkout, comme les achats de formations (marketplace). Les réservations passent
par une transaction : deux personnes ne peuvent pas prendre la dernière place en même temps.
"""
import logging
from datetime import timedelta
from decimal import Decimal

import stripe
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from marketplace.services import PaymentNotConfigured, _configure_stripe, compute_tax

from .models import DUREE_OFFRE, DUREE_RETENUE, ListeAttente, Reservation, SessionFormation

logger = logging.getLogger(__name__)


class ReservationImpossible(Exception):
    """La place ne peut pas être réservée : le message est affiché à l'étudiant."""


def _cents(montant):
    return int((Decimal(montant) * 100).to_integral_value())


def emails_administrateurs():
    User = get_user_model()
    admins = User.objects.filter(is_active=True).exclude(email="")
    return [u.email for u in admins if u.is_platform_admin]


def _envoyer(sujet, texte, destinataires):
    if destinataires:
        send_mail(sujet, texte, settings.DEFAULT_FROM_EMAIL, destinataires, fail_silently=True)


# ---------------------------------------------------------------- réserver et payer

def offre_de(session, user, now=None):
    """L'inscription de l'utilisateur sur la liste d'attente, si une place lui est offerte en ce moment."""
    attente = session.liste_attente.filter(user=user).first()
    return attente if attente and attente.offre_active(now) else None


def peut_reserver(session, user, now=None):
    """(True, "") si l'utilisateur peut réserver maintenant, sinon (False, la raison)."""
    now = now or timezone.now()
    if session.reservations.filter(user=user, statut=Reservation.Statut.PAYEE).exists():
        return False, "Vous avez déjà votre place dans cette session."
    if offre_de(session, user, now):
        return True, ""                         # une place lui est gardée, même après la date limite
    if not session.inscriptions_ouvertes(now):
        return False, "Les inscriptions à cette session sont fermées."
    if session.places_restantes(now) <= 0:
        return False, "Il n'y a plus de place disponible pour le moment."
    return True, ""


def reserver(session, user, now=None):
    """Retient une place 30 minutes et renvoie la réservation (à payer). Gratuit : la place est payée tout de suite."""
    now = now or timezone.now()
    with transaction.atomic():
        session = SessionFormation.objects.select_for_update().get(pk=session.pk)
        # une ancienne réservation non payée de cette personne est remplacée
        session.reservations.filter(user=user, statut=Reservation.Statut.EN_ATTENTE).update(statut=Reservation.Statut.ANNULEE)
        possible, raison = peut_reserver(session, user, now)
        if not possible:
            raise ReservationImpossible(raison)
        reservation = Reservation.objects.create(
            session=session, user=user, montant=session.prix, expire_le=now + DUREE_RETENUE)
    if session.prix <= 0:
        confirmer_paiement(reservation)
    return reservation


def ouvrir_paiement(reservation):
    """Crée le paiement Stripe Checkout de la réservation et renvoie son adresse."""
    _configure_stripe()
    taxe, detail = compute_tax(reservation.montant)
    lignes = [{"quantity": 1, "price_data": {
        "currency": settings.CURRENCY, "unit_amount": _cents(reservation.montant),
        "product_data": {"name": f"Session de formation : {reservation.session.titre}"}}}]
    if taxe > 0:
        lignes.append({"quantity": 1, "price_data": {
            "currency": settings.CURRENCY, "unit_amount": _cents(taxe),
            "product_data": {"name": "Taxes (" + ", ".join(detail) + ")"}}})
    paiement = stripe.checkout.Session.create(
        mode="payment", line_items=lignes, customer_email=reservation.user.email or None,
        client_reference_id=f"cohorte-{reservation.pk}",
        metadata={"kind": "cohorte", "reservation_id": str(reservation.pk)},
        expires_at=int((reservation.expire_le + timedelta(minutes=1)).timestamp()),   # ← plus de paiement après
        success_url=f"{settings.SITE_URL}{reverse('cohortes:paiement_succes')}?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{settings.SITE_URL}{reservation.session.get_absolute_url()}",
    )
    reservation.stripe_session_id = paiement.id
    reservation.save(update_fields=["stripe_session_id"])
    return paiement.url


def confirmer_paiement(reservation):
    """Marque la réservation comme payée (une seule fois), retire la personne de la liste d'attente,
    puis ferme la session si elle est complète."""
    with transaction.atomic():
        reservation = Reservation.objects.select_for_update().get(pk=reservation.pk)
        if reservation.statut == Reservation.Statut.PAYEE:
            return reservation
        reservation.statut, reservation.payee_le = Reservation.Statut.PAYEE, timezone.now()
        reservation.save(update_fields=["statut", "payee_le"])
        ListeAttente.objects.filter(session=reservation.session, user=reservation.user).delete()
    session = reservation.session
    _envoyer(f"Votre place est réservée : {session.titre}",
             f"Bonjour {reservation.user.username},\n\nVotre paiement est reçu : votre place dans la session "
             f"« {session.titre} » est réservée.\nDébut : {session.date_debut:%d/%m/%Y}.\n\n"
             f"Votre espace de la session : {settings.SITE_URL}{reverse('cohortes:espace', args=[session.slug])}\n",
             [reservation.user.email] if reservation.user.email else [])
    if session.est_complete():
        cloturer(session, raison="complète")
    return reservation


def verifier_paiement_stripe(stripe_session_id, user=None):
    """Au retour de Stripe : vérifie le paiement auprès de Stripe et confirme la réservation."""
    reservation = Reservation.objects.filter(stripe_session_id=stripe_session_id)
    if user is not None:
        reservation = reservation.filter(user=user)
    reservation = reservation.select_related("session", "user").first()
    if reservation is None:
        return None
    _configure_stripe()
    paiement = stripe.checkout.Session.retrieve(stripe_session_id)
    if paiement.get("payment_status") == "paid":
        confirmer_paiement(reservation)
        reservation.refresh_from_db()
    return reservation


def traiter_evenement_stripe(event):
    """Appelé par le webhook Stripe. Renvoie True si l'événement concernait une session de formation."""
    objet = event["data"]["object"]
    if (objet.get("metadata") or {}).get("kind") != "cohorte":
        return False
    if event["type"] in {"checkout.session.completed", "checkout.session.async_payment_succeeded"} \
            and objet.get("payment_status") == "paid":
        reservation = Reservation.objects.filter(
            pk=objet["metadata"].get("reservation_id"), stripe_session_id=objet.get("id")).first()
        if reservation:
            confirmer_paiement(reservation)
    return True


# ---------------------------------------------------------------- fermer et liste d'attente

def cloturer(session, raison):
    """Ferme la session une seule fois et envoie la liste des participants aux administrateurs."""
    if SessionFormation.objects.filter(pk=session.pk, cloturee_le__isnull=True).update(cloturee_le=timezone.now()) == 0:
        return False
    participants = list(session.participants().select_related("user"))
    lignes = "\n".join(f"• {r.user.get_full_name() or r.user.username} — {r.user.email}" for r in participants) or "• (aucun)"
    _envoyer(f"Session {raison} : {session.titre}",
             f"La session « {session.titre} » est {raison}.\n"
             f"Participants ({len(participants)} sur {session.places} places) :\n{lignes}\n\n"
             f"Début : {session.date_debut:%d/%m/%Y}.\n"
             f"Administration : {settings.SITE_URL}{reverse('admin:cohortes_sessionformation_change', args=[session.pk])}\n",
             emails_administrateurs())
    return True


def verifier_cloture(session, now=None):
    """À la date limite (même si elle n'est pas complète), la session est clôturée et l'administrateur prévenu."""
    if session.cloturee_le is None and session.date_limite_passee(now):
        return cloturer(session, raison="clôturée (date limite atteinte)")
    return False


def rejoindre_liste_attente(session, user):
    if session.reservations.filter(user=user, statut=Reservation.Statut.PAYEE).exists():
        raise ReservationImpossible("Vous avez déjà votre place dans cette session.")
    attente, cree = ListeAttente.objects.get_or_create(session=session, user=user)
    return attente, cree


def annuler_reservation(reservation):
    """Désistement d'un participant (le remboursement se fait dans Stripe) : la place est libérée
    et la première personne de la liste d'attente est prévenue."""
    if reservation.statut == Reservation.Statut.ANNULEE:
        return None
    reservation.statut = Reservation.Statut.ANNULEE
    reservation.save(update_fields=["statut"])
    session = reservation.session
    if not session.date_limite_passee():
        # la session redevient « non clôturée » : quand elle sera de nouveau complète, l'administrateur sera prévenu
        SessionFormation.objects.filter(pk=session.pk).update(cloturee_le=None)
    return prevenir_suivant(session)


def prevenir_suivant(session, now=None):
    """Offre une place libre à la première personne de la liste d'attente qui n'a pas encore été prévenue.
    Elle a 48 heures pour payer. Renvoie l'inscription prévenue, ou None."""
    now = now or timezone.now()
    if session.places_payees() + session.places_retenues(now) >= session.places:
        return None
    suivant = session.liste_attente.filter(prevenu_le__isnull=True).select_related("user").first()
    if suivant is None:
        return None
    suivant.prevenu_le, suivant.offre_jusqu_au = now, now + DUREE_OFFRE
    suivant.save(update_fields=["prevenu_le", "offre_jusqu_au"])
    _envoyer(f"Une place s'est libérée : {session.titre}",
             f"Bonjour {suivant.user.username},\n\nUne place s'est libérée dans la session « {session.titre} ».\n"
             f"Elle vous est gardée jusqu'au {timezone.localtime(suivant.offre_jusqu_au):%d/%m/%Y à %H:%M}.\n"
             f"Pour la réserver, payez-la ici : {settings.SITE_URL}{session.get_absolute_url()}\n\n"
             "Passé ce délai, elle sera proposée à la personne suivante.\n",
             [suivant.user.email] if suivant.user.email else [])
    return suivant


def offres_expirees(session, now=None):
    """Une offre de 48 h n'a pas été utilisée : la place passe à la personne suivante."""
    now = now or timezone.now()
    for attente in session.liste_attente.filter(offre_jusqu_au__lte=now):
        attente.offre_jusqu_au = None          # garde prevenu_le : elle ne sera pas reprévenue
        attente.save(update_fields=["offre_jusqu_au"])
        prevenir_suivant(session, now)


def entretien(session, now=None):
    """Tâches à faire régulièrement (à chaque visite de la page, et par la commande cloturer_sessions)."""
    offres_expirees(session, now)
    verifier_cloture(session, now)


__all__ = ["PaymentNotConfigured", "ReservationImpossible"]

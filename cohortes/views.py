import logging
from datetime import timedelta

import stripe
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import services
from .models import DocumentSession, Reservation, SessionFormation

logger = logging.getLogger(__name__)


def _peut_voir_espace(user, session):
    return user.is_authenticated and (
        user.is_platform_admin or session.reservations.filter(user=user, statut=Reservation.Statut.PAYEE).exists())


def liste(request):
    sessions = list(SessionFormation.objects.filter(publiee=True, date_debut__gte=timezone.localdate()
                                                    - timedelta(days=1)).select_related("theme"))
    for s in sessions:
        services.entretien(s)
        s.restantes = s.places_restantes()
    return render(request, "cohortes/liste.html", {"sessions": sessions})


def detail(request, slug):
    session = get_object_or_404(SessionFormation.objects.select_related("theme"), slug=slug, publiee=True)
    services.entretien(session)
    session.refresh_from_db()
    contexte = {"session": session, "restantes": session.places_restantes(), "payees": session.places_payees()}
    if request.user.is_authenticated:
        contexte.update({
            "participant": session.reservations.filter(user=request.user, statut=Reservation.Statut.PAYEE).exists(),
            "en_attente": session.liste_attente.filter(user=request.user).first(),
            "offre": services.offre_de(session, request.user),
            "peut_reserver": services.peut_reserver(session, request.user)[0],
        })
    else:
        contexte["peut_reserver"] = session.inscriptions_ouvertes() and contexte["restantes"] > 0
    return render(request, "cohortes/detail.html", contexte)


@login_required
@require_POST
def reserver(request, slug):
    session = get_object_or_404(SessionFormation, slug=slug, publiee=True)
    try:
        reservation = services.reserver(session, request.user)
    except services.ReservationImpossible as exc:
        messages.error(request, str(exc))
        return redirect(session)
    if reservation.statut == Reservation.Statut.PAYEE:      # session gratuite
        messages.success(request, "Votre place est réservée.")
        return redirect("cohortes:espace", slug=session.slug)
    try:
        return redirect(services.ouvrir_paiement(reservation))
    except services.PaymentNotConfigured as exc:
        messages.error(request, str(exc))
    except stripe.StripeError:
        logger.exception("Session de formation : paiement Stripe impossible pour la réservation %s", reservation.pk)
        messages.error(request, "Le service de paiement est indisponible. Réessayez dans un instant.")
    reservation.statut = Reservation.Statut.ANNULEE          # la place n'est plus retenue
    reservation.save(update_fields=["statut"])
    return redirect(session)


@login_required
def paiement_succes(request):
    reservation = None
    try:
        reservation = services.verifier_paiement_stripe(request.GET.get("session_id", ""), user=request.user)
    except (services.PaymentNotConfigured, stripe.StripeError):
        logger.exception("Session de formation : vérification du paiement impossible")
    if reservation is None:
        return redirect("cohortes:liste")
    if reservation.statut == Reservation.Statut.PAYEE:
        messages.success(request, "Paiement reçu : votre place est réservée.")
        return redirect("cohortes:espace", slug=reservation.session.slug)
    messages.info(request, "Votre paiement est en cours de confirmation. Vous recevrez un courriel.")
    return redirect(reservation.session)


@login_required
@require_POST
def liste_attente(request, slug):
    session = get_object_or_404(SessionFormation, slug=slug, publiee=True)
    try:
        _, cree = services.rejoindre_liste_attente(session, request.user)
    except services.ReservationImpossible as exc:
        messages.error(request, str(exc))
        return redirect(session)
    messages.success(request, "Vous êtes sur la liste d'attente. Si une place se libère, vous serez prévenu par courriel."
                     if cree else "Vous êtes déjà sur la liste d'attente.")
    return redirect(session)


@login_required
def mes_sessions(request):
    reservations = (request.user.reservations_formation.filter(statut=Reservation.Statut.PAYEE)
                    .select_related("session").order_by("session__date_debut"))
    attentes = request.user.listes_attente.select_related("session")
    return render(request, "cohortes/mes_sessions.html", {"reservations": reservations, "attentes": attentes})


@login_required
def espace(request, slug):
    session = get_object_or_404(SessionFormation, slug=slug)
    if not _peut_voir_espace(request.user, session):
        raise Http404
    return render(request, "cohortes/espace.html", {
        "session": session, "documents": session.documents.all(),
        "messages_session": session.messages.exclude(envoye_le=None),
        "participants": session.participants().select_related("user") if request.user.is_platform_admin else None,
    })


@login_required
def document(request, pk):
    doc = get_object_or_404(DocumentSession.objects.select_related("session"), pk=pk)
    if not _peut_voir_espace(request.user, doc.session):
        raise Http404
    return FileResponse(doc.fichier.open("rb"), as_attachment=True, filename=doc.fichier.name.rsplit("/", 1)[-1])

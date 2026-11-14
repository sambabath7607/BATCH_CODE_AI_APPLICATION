"""Sessions de formation à places limitées : réserver en payant, fermeture automatique (complète ou date limite),
liste d'attente prévenue au désistement, pas d'accès aux formations en ligne, espace réservé aux participants."""
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from unittest import mock

from django.contrib.admin.helpers import ACTION_CHECKBOX_NAME
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from cohortes import services
from cohortes.models import DocumentSession, ListeAttente, Reservation, SessionFormation
from courses.models import Course
from learning.models import Enrollment

PW = "pw-Solide-123"


def faux_paiement(**kwargs):
    faux_paiement.dernier = kwargs
    return SimpleNamespace(id=f"cs_test_{kwargs['metadata']['reservation_id']}", url="https://checkout.stripe.test/paiement")


@override_settings(STRIPE_SECRET_KEY="sk_test_x", SITE_URL="https://batchcodeia.com", TAX_RATES=[],
                   EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
@mock.patch("stripe.checkout.Session.create", side_effect=faux_paiement)
class SessionsTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser("samba", "admin@exemple.com", PW)
        self.prof = User.objects.create_user("prof", "prof@exemple.com", PW, role="instructor")
        self.django = Course.objects.create(instructor=self.prof, title="Django", price=Decimal("50"), is_published=True)
        self.session = SessionFormation.objects.create(
            titre="Django · Session de novembre", theme=self.django, prix=Decimal("200"), places=2,
            date_limite=timezone.now() + timedelta(days=10), date_debut=date.today() + timedelta(days=15))
        self.eleves = [User.objects.create_user(f"eleve{n}", f"eleve{n}@exemple.com", PW) for n in range(1, 5)]

    def reserver_et_payer(self, user):
        self.client.force_login(user)
        self.client.post(reverse("cohortes:reserver", args=[self.session.slug]))
        reservation = Reservation.objects.get(session=self.session, user=user, statut=Reservation.Statut.EN_ATTENTE)
        with mock.patch("stripe.checkout.Session.retrieve", return_value={"payment_status": "paid"}):
            return self.client.get(reverse("cohortes:paiement_succes") + f"?session_id={reservation.stripe_session_id}")

    def test_list_and_detail_show_places(self, _):
        page = self.client.get(reverse("cohortes:liste"))
        self.assertContains(page, "Django · Session de novembre")
        self.assertContains(page, "<strong>2</strong> place(s) disponible(s) sur 2", html=False)
        self.assertContains(self.client.get(self.session.get_absolute_url()), "Se connecter pour réserver")

    def test_booking_holds_the_place_then_payment_confirms_it(self, _):
        self.client.force_login(self.eleves[0])
        reponse = self.client.post(reverse("cohortes:reserver", args=[self.session.slug]))
        self.assertRedirects(reponse, "https://checkout.stripe.test/paiement", fetch_redirect_response=False)
        self.assertEqual(faux_paiement.dernier["line_items"][0]["price_data"]["unit_amount"], 20000)   # 200 $ en cents
        self.assertEqual(self.session.places_restantes(), 1)              # place retenue pendant le paiement
        reponse = self.reserver_et_payer(self.eleves[0])
        self.assertRedirects(reponse, reverse("cohortes:espace", args=[self.session.slug]))
        self.assertEqual(self.session.places_payees(), 1)
        self.assertIn("Votre place est réservée", mail.outbox[-1].subject)

    def test_session_closes_when_full_and_admin_receives_the_list(self, _):
        self.reserver_et_payer(self.eleves[0])
        self.reserver_et_payer(self.eleves[1])
        self.session.refresh_from_db()
        self.assertIsNotNone(self.session.cloturee_le)
        courriel = next(m for m in mail.outbox if m.subject.startswith("Session complète"))
        self.assertEqual(courriel.to, ["admin@exemple.com"])
        self.assertIn("eleve1@exemple.com", courriel.body)
        self.assertIn("eleve2@exemple.com", courriel.body)
        # un troisième élève ne peut plus réserver : il peut rejoindre la liste d'attente
        self.client.force_login(self.eleves[2])
        self.client.post(reverse("cohortes:reserver", args=[self.session.slug]))
        self.assertFalse(Reservation.objects.filter(user=self.eleves[2]).exists())
        page = self.client.get(self.session.get_absolute_url())
        self.assertContains(page, "Complet")
        self.assertContains(page, "Rejoindre la liste d'attente")
        self.client.post(reverse("cohortes:liste_attente", args=[self.session.slug]))
        self.assertTrue(ListeAttente.objects.filter(session=self.session, user=self.eleves[2]).exists())

    def test_last_place_cannot_be_taken_twice_during_payment(self, _):
        self.reserver_et_payer(self.eleves[0])
        self.client.force_login(self.eleves[1])
        self.client.post(reverse("cohortes:reserver", args=[self.session.slug]))       # retient la dernière place
        self.client.force_login(self.eleves[2])
        self.client.post(reverse("cohortes:reserver", args=[self.session.slug]))
        self.assertFalse(Reservation.objects.filter(user=self.eleves[2]).exists())
        # 30 minutes plus tard, la place retenue et non payée est libérée
        Reservation.objects.filter(user=self.eleves[1]).update(expire_le=timezone.now() - timedelta(minutes=1))
        self.assertEqual(self.session.places_restantes(), 1)

    def test_deadline_closes_an_incomplete_session_with_its_participants(self, _):
        self.reserver_et_payer(self.eleves[0])
        SessionFormation.objects.filter(pk=self.session.pk).update(date_limite=timezone.now() - timedelta(hours=1))
        mail.outbox.clear()
        self.client.get(reverse("cohortes:liste"))                 # la vérification se fait à la visite (et par la commande)
        self.session.refresh_from_db()
        self.assertIsNotNone(self.session.cloturee_le)
        self.assertEqual(len([m for m in mail.outbox if "date limite atteinte" in m.subject]), 1)
        self.assertEqual(self.session.places_payees(), 1)          # on fait la formation avec l'inscrit
        self.client.force_login(self.eleves[1])
        self.client.post(reverse("cohortes:reserver", args=[self.session.slug]))
        self.assertFalse(Reservation.objects.filter(user=self.eleves[1]).exists())

    def test_withdrawal_offers_the_place_to_the_waiting_list_for_48_hours(self, _):
        self.reserver_et_payer(self.eleves[0])
        self.reserver_et_payer(self.eleves[1])
        for eleve in self.eleves[2:]:
            ListeAttente.objects.create(session=self.session, user=eleve)
        mail.outbox.clear()
        self.client.force_login(self.admin)
        desiste = Reservation.objects.get(user=self.eleves[0], statut=Reservation.Statut.PAYEE)
        self.client.post(reverse("admin:cohortes_reservation_changelist"),
                         {"action": "annuler", ACTION_CHECKBOX_NAME: [desiste.pk]}, follow=True)
        self.assertEqual([m.to for m in mail.outbox if "Une place s'est libérée" in m.subject], [["eleve3@exemple.com"]])
        # la place est gardée pour eleve3 : eleve4 (même sur la liste) ne peut pas la prendre
        self.client.force_login(self.eleves[3])
        self.client.post(reverse("cohortes:reserver", args=[self.session.slug]))
        self.assertFalse(Reservation.objects.filter(user=self.eleves[3]).exists())
        # eleve3 paie sa place
        self.reserver_et_payer(self.eleves[2])
        self.assertTrue(Reservation.objects.filter(user=self.eleves[2], statut=Reservation.Statut.PAYEE).exists())
        self.assertFalse(ListeAttente.objects.filter(user=self.eleves[2]).exists())

    def test_unused_offer_goes_to_the_next_person(self, _):
        self.reserver_et_payer(self.eleves[0])
        self.reserver_et_payer(self.eleves[1])
        ListeAttente.objects.create(session=self.session, user=self.eleves[2])
        ListeAttente.objects.create(session=self.session, user=self.eleves[3])
        services.annuler_reservation(Reservation.objects.get(user=self.eleves[0], statut=Reservation.Statut.PAYEE))
        mail.outbox.clear()
        ListeAttente.objects.filter(user=self.eleves[2]).update(offre_jusqu_au=timezone.now() - timedelta(minutes=1))
        services.entretien(self.session)
        self.assertEqual([m.to for m in mail.outbox if "Une place s'est libérée" in m.subject], [["eleve4@exemple.com"]])

    def test_participants_get_no_access_to_online_courses(self, _):
        self.reserver_et_payer(self.eleves[0])
        self.assertFalse(Enrollment.objects.filter(user=self.eleves[0]).exists())

    def test_space_and_documents_are_for_participants_only(self, _):
        import tempfile
        with tempfile.TemporaryDirectory() as dossier, self.settings(MEDIA_ROOT=dossier):   # rien n'est écrit dans media/
            doc = DocumentSession.objects.create(session=self.session, titre="Plan du cours",
                                                 fichier=SimpleUploadedFile("plan.pdf", b"%PDF-1.4 test"))
            self.reserver_et_payer(self.eleves[0])
            espace = self.client.get(reverse("cohortes:espace", args=[self.session.slug]))
            self.assertContains(espace, "Plan du cours")
            telechargement = self.client.get(reverse("cohortes:document", args=[doc.pk]))
            self.assertEqual(telechargement.status_code, 200)
            telechargement.close()                                  # Windows : libérer le fichier avant de le supprimer
            self.client.force_login(self.eleves[1])                 # pas inscrit
            self.assertEqual(self.client.get(reverse("cohortes:espace", args=[self.session.slug])).status_code, 404)
            self.assertEqual(self.client.get(reverse("cohortes:document", args=[doc.pk])).status_code, 404)

    def test_stripe_webhook_confirms_the_payment(self, _):
        self.client.force_login(self.eleves[0])
        self.client.post(reverse("cohortes:reserver", args=[self.session.slug]))
        reservation = Reservation.objects.get(user=self.eleves[0])
        evenement = {"type": "checkout.session.completed", "data": {"object": {
            "id": reservation.stripe_session_id, "payment_status": "paid",
            "metadata": {"kind": "cohorte", "reservation_id": str(reservation.pk)}}}}
        self.assertTrue(services.traiter_evenement_stripe(evenement))
        reservation.refresh_from_db()
        self.assertEqual(reservation.statut, Reservation.Statut.PAYEE)

    def test_admin_message_is_emailed_to_participants(self, _):
        self.reserver_et_payer(self.eleves[0])
        mail.outbox.clear()
        self.client.force_login(self.admin)
        url = reverse("admin:cohortes_sessionformation_change", args=[self.session.pk])
        donnees = {
            "titre": self.session.titre, "theme": self.django.pk, "description": "", "prix": "200", "places": "2",
            "date_limite_0": timezone.localtime(self.session.date_limite).strftime("%Y-%m-%d"),
            "date_limite_1": timezone.localtime(self.session.date_limite).strftime("%H:%M:%S"),
            "date_debut": self.session.date_debut.isoformat(), "date_fin": "", "publiee": "on",
            "_save": "Enregistrer",
        }
        for prefixe, total in [("reservations", 1), ("liste_attente", 0), ("documents", 0), ("messages", 1)]:
            donnees.update({f"{prefixe}-TOTAL_FORMS": str(total), f"{prefixe}-INITIAL_FORMS": "1" if prefixe == "reservations" else "0",
                            f"{prefixe}-MIN_NUM_FORMS": "0", f"{prefixe}-MAX_NUM_FORMS": "1000"})
        donnees["reservations-0-id"] = str(Reservation.objects.get(user=self.eleves[0]).pk)
        donnees["reservations-0-session"] = str(self.session.pk)
        donnees.update({"messages-0-sujet": "Bienvenue", "messages-0-texte": "Rendez-vous lundi à 18 h.",
                        "messages-0-session": str(self.session.pk)})
        reponse = self.client.post(url, donnees)
        self.assertEqual(reponse.status_code, 302, getattr(reponse, "context", None) and reponse.context.get("errors"))
        self.assertEqual([m.to for m in mail.outbox], [["eleve1@exemple.com"]])
        self.assertIn("Bienvenue", mail.outbox[0].subject)

    def test_only_the_administrator_manages_sessions(self, _):
        self.client.force_login(self.prof)
        self.assertNotEqual(self.client.get(reverse("admin:cohortes_sessionformation_add")).status_code, 200)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("admin:cohortes_sessionformation_add")).status_code, 200)

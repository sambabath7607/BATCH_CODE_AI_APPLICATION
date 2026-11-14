"""Factures : numéro séquentiel par année (FAC-2026-000001) et PDF (ReportLab), générés en tâche de fond."""
from decimal import Decimal
from io import BytesIO

from django.conf import settings
from django.core.files.base import ContentFile
from django.db import IntegrityError, transaction
from django.utils import timezone

from .models import Invoice, Payment


def next_number(year=None):
    year = year or timezone.now().year
    prefix = f"FAC-{year}-"
    last = Invoice.objects.filter(number__startswith=prefix).order_by("-number").values_list("number", flat=True).first()
    seq = int(last.rsplit("-", 1)[1]) + 1 if last else 1
    return f"{prefix}{seq:06d}"


def create_invoice(payment):
    """Crée la facture d'un paiement réussi (une seule par paiement)."""
    if payment.user_id is None or payment.kind == Payment.Kind.REFUND:
        return None
    existing = Invoice.objects.filter(payment=payment).first()
    if existing:
        return existing
    rates = sum((rate for _, rate in settings.TAX_RATES), Decimal("0"))
    subtotal = (payment.amount / (1 + rates / 100)).quantize(Decimal("0.01")) if rates else payment.amount
    for _attempt in range(5):  # deux factures émises au même instant : on reprend le numéro suivant
        try:
            with transaction.atomic():
                return Invoice.objects.create(
                    number=next_number(), user=payment.user, payment=payment, subtotal=subtotal,
                    tax_amount=payment.amount - subtotal, total=payment.amount, currency=payment.currency,
                    billing_name=payment.user.get_full_name() or payment.user.username, billing_email=payment.user.email,
                )
        except IntegrityError:
            existing = Invoice.objects.filter(payment=payment).first()
            if existing:
                return existing
    raise RuntimeError("Numéro de facture impossible à attribuer.")


def render_pdf(invoice):
    from reportlab.lib.pagesizes import LETTER
    from reportlab.lib.units import cm
    from reportlab.pdfgen import canvas

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=LETTER)
    width, height = LETTER
    y = height - 2.5 * cm
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(2 * cm, y, settings.COMPANY_NAME)
    pdf.setFont("Helvetica", 10)
    pdf.drawRightString(width - 2 * cm, y, f"Facture {invoice.number}")
    y -= 0.6 * cm
    pdf.drawString(2 * cm, y, settings.COMPANY_LEGAL_NAME)
    pdf.drawRightString(width - 2 * cm, y, invoice.issued_at.strftime("%Y-%m-%d"))
    y -= 0.5 * cm
    pdf.drawString(2 * cm, y, settings.COMPANY_ADDRESS)
    y -= 1.4 * cm
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(2 * cm, y, "Facturé à")
    pdf.setFont("Helvetica", 10)
    y -= 0.55 * cm
    pdf.drawString(2 * cm, y, invoice.billing_name)
    y -= 0.5 * cm
    pdf.drawString(2 * cm, y, invoice.billing_email)
    y -= 1.4 * cm
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(2 * cm, y, "Description")
    pdf.drawRightString(width - 2 * cm, y, "Montant")
    pdf.line(2 * cm, y - 0.2 * cm, width - 2 * cm, y - 0.2 * cm)
    pdf.setFont("Helvetica", 10)
    y -= 0.8 * cm
    pdf.drawString(2 * cm, y, (invoice.payment.description or "Paiement")[:90])
    pdf.drawRightString(width - 2 * cm, y, f"{invoice.subtotal:.2f} {invoice.currency.upper()}")
    for label, value in (("Taxes", invoice.tax_amount), ("Total", invoice.total)):
        y -= 0.6 * cm
        pdf.drawString(width - 8 * cm, y, label)
        pdf.drawRightString(width - 2 * cm, y, f"{value:.2f} {invoice.currency.upper()}")
    if settings.TAX_NUMBERS:
        y -= 1.2 * cm
        pdf.setFont("Helvetica", 8)
        pdf.drawString(2 * cm, y, settings.TAX_NUMBERS)
    pdf.setFont("Helvetica", 8)
    pdf.drawString(2 * cm, 1.8 * cm, f"Paiement par Stripe · référence {invoice.payment.provider_reference[:40]}")
    pdf.showPage()
    pdf.save()
    return buffer.getvalue()


def attach_pdf(invoice):
    invoice.pdf.save(f"{invoice.number}.pdf", ContentFile(render_pdf(invoice)), save=True)
    return invoice

"""Certificat de réussite en PDF (une page, paysage)."""
from io import BytesIO

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas


def render_certificate(name, course_title, instructor, date, code, verify_url):
    buf = BytesIO()
    width, height = landscape(A4)
    pdf = canvas.Canvas(buf, pagesize=(width, height))
    pdf.setTitle(f"Certificat — {course_title}")
    pdf.setFillColor(HexColor("#060b1f"))
    pdf.rect(0, 0, width, height, fill=1, stroke=0)
    pdf.setStrokeColor(HexColor("#3b82f6"))
    pdf.setLineWidth(3)
    pdf.rect(28, 28, width - 56, height - 56, fill=0, stroke=1)
    pdf.setFillColor(HexColor("#34d399"))
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawCentredString(width / 2, height - 90, "BATCH CODE IA")
    pdf.setFillColor(HexColor("#ffffff"))
    pdf.setFont("Helvetica-Bold", 34)
    pdf.drawCentredString(width / 2, height - 150, "Attestation de formation")
    pdf.setFont("Helvetica", 14)
    pdf.setFillColor(HexColor("#9fb0cc"))
    pdf.drawCentredString(width / 2, height - 200, "Décerné à")
    pdf.setFillColor(HexColor("#ffffff"))
    pdf.setFont("Helvetica-Bold", 30)
    pdf.drawCentredString(width / 2, height - 245, name[:60])
    pdf.setFont("Helvetica", 14)
    pdf.setFillColor(HexColor("#9fb0cc"))
    pdf.drawCentredString(width / 2, height - 285, "pour avoir terminé avec succès le cours")
    pdf.setFillColor(HexColor("#a78bfa"))
    pdf.setFont("Helvetica-Bold", 22)
    pdf.drawCentredString(width / 2, height - 325, course_title[:70])
    pdf.setFillColor(HexColor("#9fb0cc"))
    pdf.setFont("Helvetica", 12)
    pdf.drawCentredString(width / 2, height - 375, f"Délivré le {date:%d/%m/%Y} · Professeur : {instructor}")
    pdf.setFont("Helvetica", 10)
    pdf.drawCentredString(width / 2, 78, f"Code de vérification : {code}")
    pdf.drawCentredString(width / 2, 62, verify_url)
    pdf.showPage()
    pdf.save()
    return buf.getvalue()

from django.utils.translation import gettext
import json

from django.conf import settings
from django.contrib import messages
from django.core import signing
from django.core.mail import send_mail
from django.db.models import Avg, Count, Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .forms import ContactForm, NewsletterForm
from .models import Subscriber

from accounts import security
from courses.models import Course, Lesson
from courses.utils import lesson_count


def _published_courses():
    return (
        Course.objects.filter(is_published=True)
        .select_related("instructor", "category")
        .annotate(avg_rating=Avg("reviews__rating"), n_students=Count("enrollments", distinct=True)).annotate(n_lessons=lesson_count())
    )


def home(request):
    courses = _published_courses().order_by("position", "-id")[:3]  # les 3 premières positions
    return render(request, "pages/home.html", {"courses": courses})


def about(request):
    return render(request, "pages/about.html")


def careers(request):
    return render(request, "pages/careers.html")


def security_page(request):
    return render(request, "pages/security.html")


def projects(request):
    """Cours orientés projets : ceux dont le titre ou la description parlent de « projet »."""
    courses = (
        _published_courses()
        .filter(Q(title__icontains="projet") | Q(subtitle__icontains="projet") | Q(description__icontains="projet"))
        .order_by("-created_at")[:12]
    )
    return render(request, "pages/projects.html", {"courses": courses})


def resources(request):
    """Leçons en aperçu gratuit des cours publiés : lisibles sans achat."""
    previews = (
        Lesson.objects.filter(is_preview=True, module__course__is_published=True)
        .select_related("module__course")
        .order_by("-module__course__created_at", "module__order", "order")[:12]
    )
    return render(request, "pages/resources.html", {"previews": previews})


SAMPLES = {
    "python": "# Atelier Python : écrivez, puis cliquez sur Exécuter\nnoms = [\"Ada\", \"Alan\", \"Grace\"]\nfor nom in noms:\n    print(f\"Bonjour, {nom} !\")\n",
    "javascript": "// Atelier JavaScript : écrivez, puis cliquez sur Exécuter\nconst noms = [\"Ada\", \"Alan\", \"Grace\"];\nfor (const nom of noms) {\n  console.log(`Bonjour, ${nom} !`);\n}\n",
    "html": "<!doctype html>\n<html lang=\"fr\">\n<head>\n  <meta charset=\"utf-8\">\n  <style>\n    body { font-family: sans-serif; padding: 24px; }\n    h1 { color: #2563eb; }\n  </style>\n</head>\n<body>\n  <h1>Ma première page</h1>\n  <p>Modifiez ce code : l'aperçu se met à jour tout seul.</p>\n  <button onclick=\"this.textContent = 'Cliqué !'\">Cliquez-moi</button>\n</body>\n</html>\n",
    "css": "/* Atelier CSS : changez les règles, l'aperçu suit */\nbody { font-family: sans-serif; padding: 24px; background: #f4f7ff; }\n.carte { max-width: 320px; padding: 20px; border-radius: 16px; background: white; box-shadow: 0 10px 30px rgba(37, 99, 235, .2); }\n.carte h2 { margin-top: 0; color: #2563eb; }\n.bouton { padding: 10px 18px; border: 0; border-radius: 10px; background: #2563eb; color: white; }\n",
    "sql": "-- Atelier SQL : la base contient une table « etudiants »\nSELECT nom, ville\nFROM etudiants\nWHERE ville = 'Montréal'\nORDER BY nom;\n",
}

CONTEXTS = {
    "css": "<div class=\"carte\">\n  <h2>Cours de CSS</h2>\n  <p>Une carte à mettre en forme.</p>\n  <button class=\"bouton\">S'inscrire</button>\n</div>\n",
    "sql": "CREATE TABLE etudiants (id INTEGER PRIMARY KEY, nom TEXT, ville TEXT, age INTEGER);\nINSERT INTO etudiants (nom, ville, age) VALUES\n  ('Ada', 'Montréal', 28), ('Alan', 'Québec', 34), ('Grace', 'Montréal', 41), ('Linus', 'Laval', 23);\n",
}


def playground(request):
    """Atelier libre : l'étudiant essaie du code sans être inscrit à un cours."""
    return render(
        request,
        "pages/playground.html",
        {"samples": json.dumps(SAMPLES), "contexts": json.dumps(CONTEXTS), "starter": SAMPLES["python"]},
    )


# ------------------------------------------------------------------ pages légales


def terms(request):
    return render(request, "pages/terms.html", _legal_context())


def privacy(request):
    return render(request, "pages/privacy.html", _legal_context())


def refund_policy(request):
    return render(request, "pages/refund_policy.html", _legal_context())


def _legal_context():
    return {
        "legal_name": settings.COMPANY_LEGAL_NAME,
        "address": settings.COMPANY_ADDRESS,
        "privacy_officer": settings.PRIVACY_OFFICER_NAME,
        "refund_days": settings.REFUND_WINDOW_DAYS,
        "refund_progress": settings.REFUND_MAX_PROGRESS,
    }


def faq(request):
    return render(request, "pages/faq.html", {"refund_days": settings.REFUND_WINDOW_DAYS})


# ---------------------------------------------------------------------- contact


def contact(request):
    initial = {}
    if request.user.is_authenticated:
        initial = {"name": request.user.get_full_name() or request.user.username, "email": request.user.email}
    form = ContactForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        if security.rate_limited("contact", security.client_ip(request)):
            messages.error(request, security.too_many_requests_message())
            return render(request, "pages/contact.html", {"form": form})
        message = form.save()
        try:
            send_mail(
                f"[Contact] {message.subject}",
                f"De : {message.name} <{message.email}>\n\n{message.message}",
                settings.DEFAULT_FROM_EMAIL,
                [settings.CONTACT_EMAIL],
                fail_silently=True,
            )
        except Exception:  # le message reste enregistré dans l'administration
            pass
        messages.success(request, gettext("Message envoyé. Nous vous répondons dès que possible."))
        return redirect("pages:contact")
    return render(request, "pages/contact.html", {"form": form})


# ------------------------------------------------------------------- infolettre

UNSUBSCRIBE_SALT = "newsletter-unsubscribe"


@require_POST
def newsletter_subscribe(request):
    form = NewsletterForm(request.POST)
    if form.is_valid() and security.rate_limited("newsletter", security.client_ip(request)):
        messages.error(request, security.too_many_requests_message())
    elif form.is_valid():
        email = form.cleaned_data["email"].lower()
        sub, created = Subscriber.objects.get_or_create(email=email)
        if not created and not sub.active:
            sub.active = True
            sub.save(update_fields=["active"])
        messages.success(request, gettext("Merci ! Vous êtes inscrit à l'infolettre. Vous pouvez vous désabonner à tout moment."))
    else:
        messages.error(request, "Adresse courriel invalide.")
    return redirect(request.POST.get("next") if (request.POST.get("next") or "").startswith("/") else "pages:home")


def newsletter_unsubscribe_token(email):
    return signing.dumps(email, salt=UNSUBSCRIBE_SALT)


def newsletter_unsubscribe(request, token):
    try:
        email = signing.loads(token, salt=UNSUBSCRIBE_SALT)
    except signing.BadSignature:
        messages.error(request, gettext("Lien de désabonnement invalide."))
        return redirect("pages:home")
    Subscriber.objects.filter(email=email).update(active=False)
    messages.success(request, gettext("Vous êtes désabonné de l'infolettre."))
    return redirect("pages:home")


# ------------------------------------------------------- référencement et PWA


def robots_txt(request):
    base = settings.SITE_URL.rstrip("/")
    private = ["compte", "professeur", "statistiques", "apprendre", "commandes", "acheter", "messages", "seances", "equipes", "notifications",
               "dashboard", "client", "billing", "design-system", "academy/dashboard", "academy/progress", "academy/certificates",
               "automation/hooks", "automation/executions", "automation/workflows/nouveau"]
    lines = ["User-agent: *", "Disallow: /admin/", "Disallow: /api/"]
    for code, _name in settings.LANGUAGES:
        prefix = "" if code == settings.LANGUAGE_CODE else f"/{code}"
        lines += [f"Disallow: {prefix}/{name}/" for name in private]
    lines.append(f"Sitemap: {base}/sitemap.xml")
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain; charset=utf-8")


def manifest(request):
    data = {
        "name": settings.COMPANY_NAME,
        "short_name": "Batch Code IA",
        "description": gettext("Formations en programmation et en intelligence artificielle."),
        "lang": "fr-CA",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#050918",
        "theme_color": "#060b1f",
        "icons": [
            {"src": "/static/img/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
            {"src": "/static/img/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ],
    }
    return JsonResponse(data, content_type="application/manifest+json")


def service_worker(request):
    """Le service worker doit être servi depuis la racine pour contrôler tout le site."""
    from django.template.loader import render_to_string

    response = HttpResponse(render_to_string("pages/sw.js"), content_type="application/javascript")
    response["Cache-Control"] = "no-cache"
    return response


def offline(request):
    return render(request, "pages/offline.html")


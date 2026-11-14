from django.contrib.sitemaps.views import sitemap
from django.urls import path

from . import views
from .sitemaps import SITEMAPS

app_name = "pages"

urlpatterns = [
    path("", views.home, name="home"),
    path("atelier/", views.playground, name="playground"),
    path("projets/", views.projects, name="projects"),
    path("ressources/", views.resources, name="resources"),
    path("a-propos/", views.about, name="about"),
    path("carrieres/", views.careers, name="careers"),
    path("securite/", views.security_page, name="security"),
    path("contact/", views.contact, name="contact"),
    path("faq/", views.faq, name="faq"),
    path("conditions/", views.terms, name="terms"),
    path("confidentialite/", views.privacy, name="privacy"),
    path("remboursement/", views.refund_policy, name="refund_policy"),
    path("infolettre/", views.newsletter_subscribe, name="newsletter"),
    path("infolettre/desinscription/<str:token>/", views.newsletter_unsubscribe, name="newsletter_unsubscribe"),
    path("sitemap.xml", sitemap, {"sitemaps": SITEMAPS}, name="sitemap"),
    path("robots.txt", views.robots_txt, name="robots"),
    path("manifest.webmanifest", views.manifest, name="manifest"),
    path("sw.js", views.service_worker, name="service_worker"),
    path("hors-ligne/", views.offline, name="offline"),
]

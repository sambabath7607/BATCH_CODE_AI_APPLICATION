from django.contrib import admin
from django.conf.urls.i18n import i18n_patterns
from django.urls import include, path

from django.views.generic import RedirectView

from billing.admin_views import revenue_dashboard
from core.urls import monitoring_urlpatterns
from accounts.views import ThrottledLoginView, ThrottledPasswordResetView, instructor_profile, set_language

urlpatterns = [
    # L'administration passe par la même connexion (limitation des essais et double authentification).
    path("langue/setlang/", set_language, name="set_language"),  # sans préfixe
    path("admin/login/", RedirectView.as_view(url="/compte/login/?next=/admin/", query_string=False)),
    path("admin/revenus/", admin.site.admin_view(revenue_dashboard), name="revenue_dashboard"),
    path("admin/", admin.site.urls),
    path("api/", include("api.urls")),
] + monitoring_urlpatterns

# Pages publiques : français sans préfixe, anglais sous /en/. Les adresses sans préfixe (webhooks Stripe et Mux,
# retour OAuth, sitemap, robots.txt, service worker) restent donc celles que les services externes connaissent.
urlpatterns += i18n_patterns(
    path("compte/login/", ThrottledLoginView.as_view(), name="login"),
    path("compte/password_reset/", ThrottledPasswordResetView.as_view(), name="password_reset"),
    path("compte/", include("django.contrib.auth.urls")),
    path("compte/", include("accounts.urls")),
    path("professeurs/<str:username>/", instructor_profile, name="instructor_profile"),
    path("seances/", include("live.urls")),
    path("sessions/", include("cohortes.urls")),
    path("messages/", include("chat.urls")),
    path("notifications/", include("notifications.urls")),
    path("statistiques/", include("analytics.urls")),
    path("ia/", include("ai_engine.urls")),
    path("", include("core.urls")),
    path("software/", include("catalog.urls")),
    path("academy/", include("academy.urls")),
    path("ai/", include("agents.urls")),
    path("automation/", include("automation.urls")),
    path("client/support/", include("support.urls")),
    path("", include("content.urls")),
    path("", include("dashboard.urls")),
    path("billing/", include("billing.urls")),
    path("", include("solutions.urls")),
    path("", include("pages.urls")),
    path("", include("marketplace.urls")),
    path("", include("learning.urls")),
    path("", include("courses.urls")),
    prefix_default_language=False,
)

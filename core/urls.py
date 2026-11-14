from django.urls import path

from . import metrics, views

app_name = "core"

urlpatterns = [
    path("design-system/", views.design_system, name="design_system"),
]

# Sans préfixe de langue (voir config/urls.py) : adresses fixes pour la surveillance.
monitoring_urlpatterns = [
    path("health/", metrics.health, name="health"),
    path("api/health/", metrics.health, name="api_health"),
    path("metrics/", metrics.metrics, name="metrics"),
]

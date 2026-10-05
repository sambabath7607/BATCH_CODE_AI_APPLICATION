from django.urls import path

from . import views

app_name = "analytics"

urlpatterns = [
    path("", views.admin_dashboard, name="admin_dashboard"),
    path("cours-et-professeurs/", views.admin_overview, name="admin_overview"),
]

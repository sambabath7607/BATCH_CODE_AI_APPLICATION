from django.urls import path

from . import views

app_name = "cohortes"

urlpatterns = [
    path("", views.liste, name="liste"),
    path("mes-sessions/", views.mes_sessions, name="mes_sessions"),
    path("paiement/succes/", views.paiement_succes, name="paiement_succes"),
    path("documents/<int:pk>/", views.document, name="document"),
    path("<slug:slug>/", views.detail, name="detail"),
    path("<slug:slug>/reserver/", views.reserver, name="reserver"),
    path("<slug:slug>/liste-attente/", views.liste_attente, name="liste_attente"),
    path("<slug:slug>/espace/", views.espace, name="espace"),
]

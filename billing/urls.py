from django.urls import path

from . import views

app_name = "billing"

urlpatterns = [
    path("abonnement/<slug:slug>/", views.subscribe, name="subscribe"),
    path("abonnement/succes/retour/", views.subscription_success, name="subscription_success"),
    path("abonnements/<int:pk>/annuler/", views.subscription_cancel, name="subscription_cancel"),
    path("abonnements/<int:pk>/reprendre/", views.subscription_resume, name="subscription_resume"),
    path("paiement/succes/", views.checkout_success, name="checkout_success"),
    path("factures/<str:number>.pdf", views.invoice_pdf, name="invoice_pdf"),
    path("academy/<slug:slug>/ouvrir/", views.academy_open, name="academy_open"),
]

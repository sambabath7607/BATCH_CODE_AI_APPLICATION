from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    # Espace utilisateur
    path("dashboard/", views.home, name="home"),
    path("dashboard/profile/", views.profile, name="profile"),
    path("dashboard/security/", views.security, name="security"),
    path("dashboard/billing/", views.billing, name="billing"),
    path("dashboard/orders/", views.orders, name="orders"),
    path("dashboard/subscriptions/", views.subscriptions, name="subscriptions"),
    path("dashboard/notifications/", views.notifications, name="notifications"),
    # Espace client
    path("client/dashboard/", views.client_dashboard, name="client"),
    path("client/products/", views.client_products, name="client_products"),
    path("client/subscriptions/", views.client_subscriptions, name="client_subscriptions"),
    path("client/invoices/", views.client_invoices, name="client_invoices"),
]

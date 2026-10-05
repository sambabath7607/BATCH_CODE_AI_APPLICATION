from django.urls import path

from . import group_views, views

app_name = "marketplace"

urlpatterns = [
    path("acheter/<int:course_id>/", views.buy, name="buy"),
    path("parcours/<slug:slug>/acheter/", views.buy_path, name="buy_path"),
    path("commandes/<int:pk>/remboursement/", views.refund_request, name="refund_request"),
    path("professeur/paiements/", views.payouts_page, name="payouts"),
    path("professeur/paiements/configurer/", views.connect_start, name="connect_start"),
    path("professeur/paiements/retour/", views.connect_return, name="connect_return"),
    path("professeur/paiements/relance/", views.connect_refresh, name="connect_refresh"),
    path("professeur/paiements/tableau/", views.connect_dashboard, name="connect_dashboard"),
    path("abonnement/", views.membership_page, name="membership"),
    path("abonnement/commencer/", views.membership_start, name="membership_start"),
    path("abonnement/succes/", views.membership_success, name="membership_success"),
    path("abonnement/annuler/", views.membership_cancel, name="membership_cancel"),
    path("abonnement/cours/<slug:slug>/", views.membership_open_course, name="membership_open_course"),
    path("offrir/<str:kind>/<int:course_id>/", group_views.group_buy, name="group_buy"),
    path("cadeaux/<int:order_id>/", group_views.gift_detail, name="gift_detail"),
    path("cadeau/<str:code>/", group_views.gift_redeem, name="gift_redeem"),
    path("invitation/<str:token>/", group_views.seat_redeem, name="seat_redeem"),
    path("equipes/", group_views.license_list, name="licenses"),
    path("equipes/<int:pk>/", group_views.license_manage, name="license_manage"),
    path("equipes/<int:pk>/export/", group_views.license_export, name="license_export"),
    path("equipes/<int:pk>/inviter/<int:seat_id>/", group_views.license_invite, name="license_invite"),
    path("favoris/", views.wishlist, name="wishlist"),
    path("favoris/<int:course_id>/", views.wishlist_toggle, name="wishlist_toggle"),
    path("achat/succes/", views.checkout_success, name="checkout_success"),
    path("paiement/webhook/", views.stripe_webhook, name="stripe_webhook"),
    path("commandes/", views.order_list, name="orders"),
    path("commandes/<int:pk>/facture/", views.order_invoice, name="invoice"),
]

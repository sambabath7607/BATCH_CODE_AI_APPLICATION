from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("social/<str:provider>/", views.social_start, name="social_start"),
    path("social/<str:provider>/retour/", views.social_callback, name="social_callback"),
    path("social/<str:provider>/delier/", views.social_unlink, name="social_unlink"),
    path("2fa/", views.two_factor, name="two_factor"),
    path("securite/", views.account_security, name="security"),
    path("securite/2fa/activer/", views.two_factor_setup, name="two_factor_setup"),
    path("verifier/<str:token>/", views.verify_email, name="verify_email"),
    path("verifier/", views.resend_verification, name="resend_verification"),
    path("mes-donnees/", views.export_data, name="export_data"),
    path("supprimer/", views.delete_account, name="delete_account"),
    path("inscription/", views.signup, name="signup"),
    path("tableau-de-bord/", views.dashboard, name="dashboard"),
    path("profil/", views.profile, name="profile"),
]

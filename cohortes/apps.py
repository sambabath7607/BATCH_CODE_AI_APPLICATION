from django.apps import AppConfig


class CohortesConfig(AppConfig):
    """Sessions de formation à places limitées (cohortes), créées par l'administrateur et payées à la réservation."""
    default_auto_field = "django.db.models.BigAutoField"
    name = "cohortes"
    verbose_name = "Sessions de formation"

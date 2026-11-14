from django.urls import path

from . import views

app_name = "automation"

urlpatterns = [
    path("", views.home, name="home"),
    path("workflows/", views.workflows, name="workflows"),
    path("workflows/nouveau/", views.workflow_edit, name="workflow_new"),
    path("workflows/<int:pk>/", views.workflow_detail, name="workflow"),
    path("workflows/<int:pk>/modifier/", views.workflow_edit, name="workflow_edit"),
    path("workflows/<int:pk>/lancer/", views.workflow_run, name="workflow_run"),
    path("workflows/<int:pk>/activer/", views.workflow_toggle, name="workflow_toggle"),
    path("workflows/<int:pk>/supprimer/", views.workflow_delete, name="workflow_delete"),
    path("executions/<int:pk>/", views.execution_detail, name="execution"),
    path("integrations/", views.integrations, name="integrations"),
    path("integrations/nouvelle/", views.integration_edit, name="integration_new"),
    path("integrations/<int:pk>/", views.integration_edit, name="integration_edit"),
    path("solutions/", views.solutions, name="solutions"),
    path("hooks/<str:token>/", views.hook, name="hook"),
]

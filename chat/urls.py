from django.urls import path

from . import views

app_name = "chat"

urlpatterns = [
    path("", views.inbox, name="inbox"),
    path("ouvrir/<int:course_id>/", views.start, name="start"),
    path("<int:pk>/", views.thread, name="thread"),
]

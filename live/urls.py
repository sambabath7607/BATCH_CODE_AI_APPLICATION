from django.urls import path

from . import views

app_name = "live"

urlpatterns = [
    path("", views.schedule, name="schedule"),
    path("planifier/", views.create, name="create"),
    path("calendrier/<str:token>.ics", views.calendar_feed, name="calendar_feed"),
    path("<int:pk>/", views.room, name="room"),
    path("<int:pk>/enregistrement/", views.recording_save, name="recording_save"),
    path("<int:pk>/enregistrement/video/", views.recording_video, name="recording_video"),
    path("<int:pk>/enregistrement/supprimer/", views.recording_remove, name="recording_remove"),
    path("<int:pk>/calendrier.ics", views.session_ics, name="session_ics"),
    path("<int:pk>/inscription/", views.book, name="book"),
    path("<int:pk>/desinscription/", views.unbook, name="unbook"),
    path("<int:pk>/annuler/", views.cancel, name="cancel"),
]

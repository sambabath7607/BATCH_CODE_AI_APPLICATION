from django.urls import path, re_path

from . import views

app_name = "agents"

urlpatterns = [
    path("", views.home, name="home"),
    re_path(r"^(?P<category>agents|copilots|assistants|solutions)/$", views.agent_list, name="list"),
    path("<slug:slug>/", views.detail, name="detail"),
    path("<slug:slug>/discuter/", views.start, name="start"),
    path("<slug:slug>/conversations/<int:pk>/", views.conversation, name="conversation"),
    path("<slug:slug>/conversations/<int:pk>/message/", views.send, name="send"),
    path("<slug:slug>/conversations/<int:pk>/etat/", views.status, name="status"),
    path("<slug:slug>/conversations/<int:pk>/supprimer/", views.delete_conversation, name="delete"),
]

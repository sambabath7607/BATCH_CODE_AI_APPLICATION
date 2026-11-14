from django.urls import path

from . import views

app_name = "content"

urlpatterns = [
    path("blog/", views.blog, name="blog"),
    path("blog/<slug:slug>/", views.post, name="post"),
    path("docs/", views.docs, name="docs"),
    path("docs/<slug:section>/<slug:slug>/", views.doc, name="doc"),
]

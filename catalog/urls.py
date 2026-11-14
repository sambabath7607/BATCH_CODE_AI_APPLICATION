from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.home, name="home"),
    path("products/", views.products, name="products"),
    path("<slug:slug>/", views.detail, name="detail"),
]

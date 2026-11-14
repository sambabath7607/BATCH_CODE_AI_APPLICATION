from django.urls import path

from . import views

app_name = "solutions"

urlpatterns = [
    path("solutions/", views.home, name="home"),
    path("solutions/devis/", views.quote, name="quote"),
    path("solutions/<slug:slug>/", views.package_detail, name="package"),
    path("solutions/<slug:slug>/reserver/", views.book_package, name="book"),
    path("pricing/", views.pricing, name="pricing"),
]

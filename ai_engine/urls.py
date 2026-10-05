from django.urls import path

from . import views

app_name = "ai"

urlpatterns = [
    path("recommandations/", views.recommendations, name="recommendations"),
    path("lecons/<int:pk>/quiz/", views.generate_quiz, name="generate_quiz"),
    path("lecons/<int:pk>/contenu/", views.generate_lesson, name="generate_lesson"),
    path("lecons/<int:pk>/assistant/", views.tutor, name="tutor"),
    path("cours/<int:pk>/analyse-classe/", views.class_summary, name="class_summary"),
    path("quiz/<int:attempt_id>/erreurs/", views.explain_attempt, name="explain_attempt"),
    path("cours/<slug:slug>/mes-difficultes/", views.analyze_progress, name="analyze_progress"),
]

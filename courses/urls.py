from django.urls import path

from . import instructor_views as iv
from . import views

app_name = "courses"

urlpatterns = [
    # catalogue public
    path("formations/", views.course_list, name="list"),
    path("cours/<slug:slug>/", views.course_detail, name="detail"),
    path("cours/<slug:slug>/avis/", views.review_create, name="review"),
    path("cours/<slug:slug>/image/", views.course_cover, name="cover"),
    # espace professeur
    path("professeur/", iv.dashboard, name="instructor_dashboard"),
    path("professeur/revenus/", iv.earnings, name="instructor_earnings"),
    path("professeur/cours/nouveau/", iv.course_create, name="course_create"),
    path("professeur/cours/<int:pk>/", iv.course_edit, name="course_edit"),
    path("professeur/cours/<int:pk>/publication/", iv.course_toggle_publish, name="course_publish"),
    path("professeur/cours/<int:pk>/enseigner/", iv.teach_course, name="teach_course"),
    path("formations/<int:course_id>/postuler/", iv.apply_to_teach, name="apply_to_teach"),
    path("professeur/cours/<int:pk>/etudiants/", iv.course_students, name="course_students"),
    path("professeur/cours/<int:pk>/devoirs/", iv.course_assignments, name="course_assignments"),
    path("professeur/devoirs/<int:pk>/", iv.assignment_grade, name="assignment_grade"),
    path("professeur/cours/<int:pk>/modules/", iv.module_add, name="module_add"),
    path("professeur/modules/<int:pk>/supprimer/", iv.module_delete, name="module_delete"),
    path("professeur/cours/<int:pk>/lecons/nouvelle/", iv.lesson_create, name="lesson_create"),
    path("professeur/lecons/<int:pk>/", iv.lesson_edit, name="lesson_edit"),
    path("professeur/lecons/<int:pk>/mux/", iv.lesson_mux_upload, name="lesson_mux_upload"),
    path("professeur/lecons/<int:pk>/sous-titres-auto/", iv.lesson_auto_captions, name="lesson_auto_captions"),
    path("mux/webhook/", views.mux_webhook, name="mux_webhook"),
    path("professeur/lecons/<int:pk>/supprimer/", iv.lesson_delete, name="lesson_delete"),
    path("professeur/lecons/<int:pk>/quiz/", iv.quiz_edit, name="quiz_edit"),
]

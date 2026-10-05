from django.urls import path

from . import views

app_name = "learning"

urlpatterns = [
    path("parcours/", views.path_list, name="paths"),
    path("parcours/<slug:slug>/", views.path_detail, name="path_detail"),
    path("mes-cours/", views.my_courses, name="my_courses"),
    path("apprendre/<slug:slug>/", views.course_home, name="course_home"),
    path("apprendre/<slug:slug>/lecon/<int:pk>/", views.lesson_view, name="lesson"),
    path("apprendre/<slug:slug>/lecon/<int:pk>/terminer/", views.lesson_complete, name="lesson_complete"),
    path("apprendre/<slug:slug>/lecon/<int:pk>/quiz/", views.quiz_submit, name="quiz_submit"),
    path("apprendre/<slug:slug>/quiz/resultat/<int:attempt_id>/", views.quiz_result, name="quiz_result"),
    path("apprendre/<slug:slug>/certificat/", views.certificate, name="certificate"),
    path("apprendre/<slug:slug>/certificat.pdf", views.certificate_pdf, name="certificate_pdf"),
    path("apprendre/<slug:slug>/lecon/<int:pk>/devoir/", views.assignment_submit, name="assignment_submit"),
    path("apprendre/<slug:slug>/questions/", views.discussion_list, name="discussions"),
    path("apprendre/<slug:slug>/questions/<int:pk>/", views.discussion_detail, name="discussion"),
    path("classement/", views.leaderboard, name="leaderboard"),
    path("certificats/<str:code>/", views.certificate_verify, name="certificate_verify"),
    path("fichiers/lecon/<int:pk>/video/", views.lesson_video, name="lesson_video"),
    path("fichiers/lecon/<int:pk>/sous-titres.vtt", views.lesson_captions, name="lesson_captions"),
    path("fichiers/lecon/<int:pk>/pdf/", views.lesson_pdf, name="lesson_pdf"),
    path("fichiers/ressource/<int:pk>/", views.resource_download, name="resource_download"),
]

from django.urls import path

from . import views

app_name = "academy"

urlpatterns = [
    path("", views.home, name="home"),
    path("courses/", views.courses, name="courses"),
    path("courses/<slug:slug>/", views.course_detail, name="course_detail"),
    path("learning-paths/", views.learning_paths, name="learning_paths"),
    path("instructors/", views.instructors, name="instructors"),
    # Espace étudiant
    path("dashboard/", views.dashboard, name="dashboard"),
    path("my-courses/", views.my_courses, name="my_courses"),
    path("progress/", views.progress, name="progress"),
    path("projects/", views.projects, name="projects"),
    path("certificates/", views.certificates, name="certificates"),
]

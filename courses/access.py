"""Règles d'accès au contenu payant, partagées par les vues HTML et l'API."""
from .models import Course, Lesson


def is_enrolled(user, course):
    if not user.is_authenticated:
        return False
    return user.enrollments.filter(course=course).exists()


def can_manage_course(user, course):
    """Le professeur propriétaire et les administrateurs gèrent un cours."""
    return user.is_authenticated and (
        course.instructor_id == user.id or user.is_platform_admin
    )


def can_teach_course(user, course):
    """Responsable, administrateur ou professeur accepté sur cette formation."""
    if not user.is_authenticated:
        return False
    if can_manage_course(user, course):
        return True
    return course.teacher_links.filter(teacher=user, status="accepted").exists()


def can_view_course_content(user, course):
    return can_teach_course(user, course) or is_enrolled(user, course)


def can_open_lesson(user, lesson: Lesson):
    """Accès au contenu d'une leçon : aperçu gratuit, inscrit, ou gestionnaire du cours."""
    if lesson.is_preview:
        return True
    return can_view_course_content(user, lesson.module.course)


def visible_courses_for(user):
    """Cours publiés, plus les brouillons du professeur connecté."""
    qs = Course.objects.filter(is_published=True)
    if user.is_authenticated:
        qs = qs | Course.objects.filter(instructor=user)
    return qs.distinct()

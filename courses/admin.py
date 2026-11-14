from django.contrib import admin

from notifications.services import Msg, notify

from django.utils import timezone

from .models import Category, Course, CourseTeacher, Lesson, Module, Resource, Review


class ModuleInline(admin.TabularInline):
    model = Module
    extra = 0


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("position", "title", "instructor", "category", "price", "is_published", "review_status", "created_at")
    list_display_links = ("title",)
    list_editable = ("position",)  # changer un numéro : la formation qui l'avait prend l'ancien numéro (voir Course.save)
    ordering = ("position", "-created_at")
    list_filter = ("review_status", "is_published", "in_subscription", "level", "category")
    search_fields = ("title", "instructor__username")
    inlines = [ModuleInline]
    actions = ["approve", "reject"]

    @admin.action(description="Valider et publier")
    def approve(self, request, queryset):
        for course in queryset.exclude(review_status=Course.Review.APPROVED):
            course.review_status, course.is_published, course.review_note = Course.Review.APPROVED, True, ""
            course.save()
            notify(course.instructor, Msg("Cours validé : %(title)s", title=course.title), Msg("Votre cours est publié."), url=course.get_absolute_url(), email=True)

    @admin.action(description="Refuser (le cours reste en brouillon)")
    def reject(self, request, queryset):
        for course in queryset:
            course.review_status, course.is_published = Course.Review.REJECTED, False
            custom_note = course.review_note
            course.review_note = custom_note or "Voir les remarques de l'équipe."
            course.save()
            notify(course.instructor, Msg("Cours refusé : %(title)s", title=course.title), custom_note or Msg("Voir les remarques de l'équipe."),
                   url=f"/professeur/cours/{course.pk}/", email=True)


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 0
    fields = ("title", "kind", "teacher", "order", "is_preview")


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ("title", "course", "order", "is_required")
    inlines = [LessonInline]


admin.site.register(Category)
admin.site.register(Lesson)
admin.site.register(Resource)
admin.site.register(Review)


@admin.register(CourseTeacher)
class CourseTeacherAdmin(admin.ModelAdmin):
    list_display = ("teacher", "course", "status", "created_at", "decided_at")
    list_filter = ("status",)
    search_fields = ("teacher__username", "course__title")
    actions = ["accept", "reject"]

    def _decide(self, queryset, status, text):  # text : Msg avec le paramètre %(title)s
        for link in queryset.exclude(status=status):
            link.status, link.decided_at = status, timezone.now()
            link.save()
            notify(link.teacher, Msg(text, title=link.course.title),
                   Msg("Le responsable de la formation peut maintenant vous affecter des leçons.") if status == "accepted" else "",
                   url=f"/professeur/cours/{link.course_id}/enseigner/" if status == "accepted" else "/professeur/", email=True)
            if status == "accepted":
                notify(link.course.instructor, Msg("Nouveau professeur : %(user)s", user=link.teacher.username),
                       Msg("Affectez-lui des leçons dans « %(title)s ».", title=link.course.title), url=f"/professeur/cours/{link.course_id}/")

    @admin.action(description="Accepter la candidature")
    def accept(self, request, queryset):
        self._decide(queryset, CourseTeacher.Status.ACCEPTED, "Candidature acceptée : %(title)s")

    @admin.action(description="Refuser la candidature")
    def reject(self, request, queryset):
        self._decide(queryset, CourseTeacher.Status.REJECTED, "Candidature refusée : %(title)s")

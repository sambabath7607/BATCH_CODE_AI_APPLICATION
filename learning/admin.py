from django.contrib import admin

from .models import Discussion, Reply, Submission, UserBadge, LearningPath, PathCourse, Choice, Enrollment, LessonProgress, Question, Quiz, QuizAttempt


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 2


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("text", "quiz", "order")
    inlines = [ChoiceInline]


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("user", "course", "enrolled_at", "completed_at")
    list_filter = ("course",)
    search_fields = ("user__username", "course__title")


admin.site.register(Quiz)
admin.site.register(LessonProgress)
admin.site.register(QuizAttempt)


class PathCourseInline(admin.TabularInline):
    model = PathCourse
    extra = 2


@admin.register(LearningPath)
class LearningPathAdmin(admin.ModelAdmin):
    list_display = ("title", "price", "is_published")
    inlines = [PathCourseInline]


admin.site.register(Submission)
admin.site.register(Discussion)
admin.site.register(Reply)
admin.site.register(UserBadge)

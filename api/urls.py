from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("courses", views.CourseViewSet, basename="api-course")
router.register("me/enrollments", views.MyEnrollmentsView, basename="api-enrollment")
router.register("me/orders", views.MyOrdersView, basename="api-order")
router.register("instructor/courses", views.InstructorCourseViewSet, basename="api-instructor-course")

urlpatterns = [
    path("v1/", include("api.v1.urls")),  # API versionnée de la plateforme (l'ancienne API ci-dessous reste pour l'application mobile)
    path("auth/login/", views.LoginView.as_view(), name="api-login"),
    path("auth/logout/", views.LogoutView.as_view(), name="api-logout"),
    path("me/", views.MeView.as_view(), name="api-me"),
    path("lessons/<int:pk>/assignment/", views.AssignmentView.as_view(), name="api-assignment"),
    path("conversations/", views.ConversationListView.as_view(), name="api-conversations"),
    path("conversations/<int:pk>/messages/", views.ConversationMessagesView.as_view(), name="api-conversation-messages"),
    path("courses/<int:pk>/conversation/", views.ConversationStartView.as_view(), name="api-conversation-start"),
    path("live/", views.LiveSessionListView.as_view(), name="api-live"),
    path("live/<int:pk>/book/", views.LiveSessionBookView.as_view(), name="api-live-book"),
    path("me/push-token/", views.PushTokenView.as_view(), name="api-push-token"),
    path("notifications/", views.NotificationListView.as_view(), name="api-notifications"),
    path("", include(router.urls)),
    path("lessons/<int:pk>/", views.LessonView.as_view(), name="api-lesson"),
    path("lessons/<int:pk>/complete/", views.LessonCompleteView.as_view(), name="api-lesson-complete"),
    path("lessons/<int:pk>/quiz/", views.QuizView.as_view(), name="api-quiz"),
    path("checkout/", views.CheckoutView.as_view(), name="api-checkout"),
    path("ai/tutor/", views.TutorView.as_view(), name="api-ai-tutor"),
    path("ai/quiz-draft/", views.QuizDraftView.as_view(), name="api-ai-quiz-draft"),
    path("ai/recommendations/", views.RecommendationsView.as_view(), name="api-ai-recommendations"),
]

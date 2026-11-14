"""/api/v1/ — API REST versionnée (la version fait partie de l'adresse ; une v2 pourra coexister)."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter(trailing_slash=True)
router.include_root_view = False
router.register("users", views.UserViewSet, basename="user")
router.register("products", views.ProductViewSet, basename="product")
router.register("courses", views.CourseViewSet, basename="course")
router.register("orders", views.OrderViewSet, basename="order")
router.register("payments", views.PaymentViewSet, basename="payment")
router.register("invoices", views.InvoiceViewSet, basename="invoice")
router.register("plans", views.PlanViewSet, basename="plan")
router.register("subscriptions", views.SubscriptionViewSet, basename="subscription")
router.register("agents", views.AgentViewSet, basename="agent")
router.register("conversations", views.ConversationViewSet, basename="conversation")
router.register("automation/workflows", views.WorkflowViewSet, basename="workflow")
router.register("automation/executions", views.ExecutionViewSet, basename="execution")
router.register("automation/integrations", views.IntegrationViewSet, basename="integration")
router.register("notifications", views.NotificationViewSet, basename="notification")

app_name = "v1"

urlpatterns = [
    path("", views.RootView.as_view(), name="root"),
    path("auth/login/", views.AuthLoginView.as_view(), name="auth-login"),
    path("auth/logout/", views.AuthLogoutView.as_view(), name="auth-logout"),
    path("auth/register/", views.AuthRegisterView.as_view(), name="auth-register"),
    path("users/me/", views.MeView.as_view(), name="me"),
    path("", include(router.urls)),
]

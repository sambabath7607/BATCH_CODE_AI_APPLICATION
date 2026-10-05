from django.conf import settings
from django.utils import translation
from django.utils.translation import gettext, gettext_lazy
import stripe
from django.db.models import Avg, Q
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine import services as ai
from ai_engine.services import AIUnavailable
from courses.access import can_teach_course, can_open_lesson
from courses.models import Course, Lesson
from courses.publishing import publish_course
from learning.models import Enrollment, Quiz
from learning.services import LessonLocked, QuizRequired, completed_lesson_ids, grade_quiz, lock_reason, mark_lesson_complete
from marketplace.services import PaymentNotConfigured, TeacherRequired, create_checkout_session, create_order, fulfill_order

from .serializers import (
    CourseDetailSerializer,
    CourseListSerializer,
    EnrollmentDetailSerializer,
    EnrollmentSerializer,
    MeSerializer,
    SubmissionSerializer,
    InstructorCourseSerializer,
    LessonDetailSerializer,
    OrderSerializer,
    QuizAttemptSerializer,
    QuizQuestionSerializer,
)


class IsInstructor(permissions.BasePermission):
    message = gettext_lazy("Réservé aux professeurs.")

    def has_permission(self, request, view):
        return bool(request.user.is_authenticated and request.user.is_instructor)


class CourseViewSet(viewsets.ReadOnlyModelViewSet):
    """Catalogue public : seuls les cours publiés sont visibles."""

    lookup_field = "slug"

    def get_queryset(self):
        qs = Course.objects.filter(is_published=True).select_related("instructor", "category")
        params = self.request.query_params
        if q := params.get("q"):
            qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
        if category := params.get("categorie"):
            qs = qs.filter(category__slug=category)
        if params.get("gratuit") == "1":
            qs = qs.filter(price=0)
        return qs.annotate(avg=Avg("reviews__rating")).order_by("-created_at")

    def get_serializer_class(self):
        return CourseDetailSerializer if self.action == "retrieve" else CourseListSerializer


class LessonView(APIView):
    """Contenu d'une leçon : réservé aux inscrits, au professeur ou aux aperçus gratuits."""

    def get(self, request, pk):
        lesson = get_object_or_404(Lesson.objects.select_related("module__course", "prerequisite"), pk=pk)
        if not can_open_lesson(request.user, lesson):
            return Response({"detail": gettext("Achetez ce cours pour accéder à cette leçon.")}, status=status.HTTP_403_FORBIDDEN)
        enrollment = Enrollment.objects.filter(user=request.user, course=lesson.module.course).first() if request.user.is_authenticated else None
        if enrollment and (reason := lock_reason(lesson, completed_lesson_ids(enrollment))):
            return Response({"detail": reason}, status=status.HTTP_403_FORBIDDEN)
        return Response(LessonDetailSerializer(lesson, context={"user": request.user}).data)


class LessonCompleteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        lesson = get_object_or_404(Lesson.objects.select_related("module__course", "prerequisite"), pk=pk)
        enrollment = get_object_or_404(Enrollment, user=request.user, course=lesson.module.course)
        try:
            seconds = max(0, min(int(request.data.get("seconds", 0)), 4 * 3600))
        except (TypeError, ValueError):
            seconds = 0
        try:
            mark_lesson_complete(enrollment, lesson, seconds)
        except (LessonLocked, QuizRequired, AssignmentRequired) as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_409_CONFLICT)
        enrollment.refresh_from_db()
        return Response(EnrollmentSerializer(enrollment).data)


class QuizView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def _quiz(self, request, pk):
        lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=pk, kind=Lesson.Kind.QUIZ)
        enrollment = Enrollment.objects.filter(user=request.user, course=lesson.module.course).first()
        if enrollment is None and not can_teach_course(request.user, lesson.module.course):
            return None, None
        return get_object_or_404(Quiz, lesson=lesson), enrollment

    def get(self, request, pk):
        quiz, _ = self._quiz(request, pk)
        if quiz is None:
            return Response({"detail": gettext("Accès refusé.")}, status=status.HTTP_403_FORBIDDEN)
        questions = quiz.questions.prefetch_related("choices")
        return Response(
            {"title": quiz.title, "pass_mark": quiz.pass_mark, "questions": QuizQuestionSerializer(questions, many=True).data}
        )

    def post(self, request, pk):
        """Corps : {"answers": {"<id question>": <id choix>}}."""
        quiz, enrollment = self._quiz(request, pk)
        if quiz is None or enrollment is None:
            return Response({"detail": gettext("Inscrivez-vous au cours pour passer ce quiz.")}, status=status.HTTP_403_FORBIDDEN)
        raw = request.data.get("answers")
        if not isinstance(raw, dict):
            return Response({"detail": gettext("Le champ « answers » doit être un objet.")}, status=status.HTTP_400_BAD_REQUEST)
        submitted = {}
        for key, value in raw.items():
            try:
                submitted[int(key)] = int(value)
            except (TypeError, ValueError):
                continue
        try:
            attempt = grade_quiz(enrollment, quiz, submitted)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(QuizAttemptSerializer(attempt).data, status=status.HTTP_201_CREATED)


class MyEnrollmentsView(viewsets.ReadOnlyModelViewSet):
    serializer_class = EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        return EnrollmentDetailSerializer if self.action == "retrieve" else EnrollmentSerializer

    def get_queryset(self):
        return Enrollment.objects.filter(user=self.request.user).select_related("course__instructor", "course__category")


class MyOrdersView(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return self.request.user.orders.prefetch_related("items__course")


class CheckoutView(APIView):
    """Corps : {"course_ids": [1, 2]}. Renvoie l'URL de paiement Stripe (ou confirme les cours gratuits)."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        ids = request.data.get("course_ids")
        if not isinstance(ids, list) or not ids or not all(isinstance(i, int) for i in ids):
            return Response({"detail": gettext("« course_ids » doit être une liste d'identifiants.")}, status=status.HTTP_400_BAD_REQUEST)
        raw_teachers = request.data.get("teachers") or {}
        if not isinstance(raw_teachers, dict):
            return Response({"detail": gettext("« teachers » doit associer un cours à un professeur.")}, status=status.HTTP_400_BAD_REQUEST)
        teachers = {}
        for key, value in raw_teachers.items():
            try:
                teachers[int(key)] = value
            except (TypeError, ValueError):
                continue
        courses = list(Course.objects.filter(pk__in=ids, is_published=True))
        free = [c for c in courses if c.is_free]
        paid = [c for c in courses if not c.is_free]
        enrolled_free = 0
        try:
            if free and (free_order := create_order(request.user, free, teachers=teachers)):
                fulfill_order(free_order)
                enrolled_free = len(free_order.items.all())
            order = create_order(request.user, paid, teachers=teachers) if paid else None
        except TeacherRequired as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        if not paid:
            return Response({"enrolled": enrolled_free, "checkout_url": None})
        if order is None:
            return Response({"detail": gettext("Ces cours sont déjà dans votre bibliothèque.")}, status=status.HTTP_409_CONFLICT)
        try:
            session = create_checkout_session(order)
        except PaymentNotConfigured as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        except stripe.StripeError:
            return Response({"detail": gettext("Service de paiement indisponible.")}, status=status.HTTP_502_BAD_GATEWAY)
        return Response({"enrolled": enrolled_free, "order": order.number, "checkout_url": session.url}, status=status.HTTP_201_CREATED)


class InstructorCourseViewSet(viewsets.ModelViewSet):
    """Cours du professeur connecté (les administrateurs voient tous les cours)."""

    serializer_class = InstructorCourseSerializer
    permission_classes = [IsInstructor]

    def get_queryset(self):
        qs = Course.objects.all() if self.request.user.is_platform_admin else Course.objects.filter(instructor=self.request.user)
        return qs.order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)

    def perform_destroy(self, instance):
        if instance.enrollments.exists() or instance.order_items.exists():
            from rest_framework.exceptions import ValidationError

            raise ValidationError(gettext("Ce cours a des étudiants ou des ventes : dépubliez-le plutôt que de le supprimer."))
        instance.delete()

    @action(detail=True, methods=["post"])
    def publish(self, request, pk=None):
        course = self.get_object()
        state, text = publish_course(course, request.user)
        if state == "error":
            return Response({"detail": text}, status=status.HTTP_400_BAD_REQUEST)
        return Response({**self.get_serializer(course).data, "detail": text, "state": state})

    @action(detail=True, methods=["post"])
    def unpublish(self, request, pk=None):
        course = self.get_object()
        course.is_published = False
        course.save(update_fields=["is_published"])
        return Response(self.get_serializer(course).data)


# ------------------------------------------------------------------- IA

def _ai_error(exc):
    return Response({"detail": str(exc)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)


class TutorView(APIView):
    """Corps : {"lesson": 3, "question": "..."}."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=request.data.get("lesson"))
        if not can_open_lesson(request.user, lesson):
            return Response({"detail": gettext("Accès refusé à cette leçon.")}, status=status.HTTP_403_FORBIDDEN)
        try:
            return Response({"answer": ai.tutor_answer(request.user, lesson, str(request.data.get("question", "")))})
        except AIUnavailable as exc:
            return _ai_error(exc)


class QuizDraftView(APIView):
    """Génère des questions SANS les enregistrer : le professeur les relit puis les ajoute lui-même."""

    permission_classes = [IsInstructor]

    def post(self, request):
        lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=request.data.get("lesson"))
        if not can_teach_course(request.user, lesson.module.course):
            return Response({"detail": gettext("Cette leçon ne vous appartient pas.")}, status=status.HTTP_403_FORBIDDEN)
        try:
            count = int(request.data.get("count", 5))
        except (TypeError, ValueError):
            count = 5
        try:
            return Response({"questions": ai.generate_quiz(request.user, lesson, count)})
        except AIUnavailable as exc:
            return _ai_error(exc)


class RecommendationsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        try:
            picks = ai.recommend_courses(request.user)
            source = "ai"
        except AIUnavailable:
            picks = ai.heuristic_recommendations(request.user)
            source = "heuristic"
        return Response(
            {
                "source": source,
                "results": [
                    {"course": CourseListSerializer(p["course"]).data, "reason": p["reason"]} for p in picks
                ],
            }
        )


# --------------------------------------------------------------- application mobile

from django.contrib.auth import authenticate  # noqa: E402
from rest_framework.permissions import AllowAny  # noqa: E402

from accounts import security  # noqa: E402
from learning.services import AssignmentRequired, submit_assignment  # noqa: E402

from .models import ApiToken  # noqa: E402


class LoginView(APIView):
    """Corps : {"username", "password", "code"?, "device"?}. Mêmes protections que le site (blocage, 2FA)."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        username = str(request.data.get("username", ""))[:150]
        password = str(request.data.get("password", ""))
        ip = security.client_ip(request)
        if security.is_locked(username, ip):
            return Response({"detail": gettext("Trop de tentatives. Réessayez dans %(lock_minutes)s minutes.") % {"lock_minutes": security.LOCK_MINUTES}},
                            status=status.HTTP_429_TOO_MANY_REQUESTS)
        user = authenticate(request, username=username, password=password)
        if user is None:
            security.record_failure(username, ip)
            return Response({"detail": "Identifiants incorrects."}, status=status.HTTP_401_UNAUTHORIZED)
        if user.totp_enabled:
            code = str(request.data.get("code", ""))
            if not code:
                return Response({"detail": gettext("Entrez le code de votre application d'authentification."), "two_factor_required": True},
                                status=status.HTTP_401_UNAUTHORIZED)
            if not security.verify_totp(user, code):
                security.record_failure(username, ip)
                return Response({"detail": gettext("Code invalide ou déjà utilisé."), "two_factor_required": True},
                                status=status.HTTP_401_UNAUTHORIZED)
        security.clear_failures(username)
        token = ApiToken.issue(user, str(request.data.get("device", "")))
        return Response({"token": token, "user": MeSerializer(user).data})


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        if isinstance(request.auth, ApiToken):
            request.auth.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(MeSerializer(request.user).data)


class AssignmentView(APIView):
    """Corps : {"text"}. Rend (ou met à jour) le devoir d'une leçon de type « devoir »."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        lesson = get_object_or_404(Lesson.objects.select_related("module__course", "prerequisite"), pk=pk, kind=Lesson.Kind.ASSIGNMENT)
        enrollment = get_object_or_404(Enrollment, user=request.user, course=lesson.module.course)
        text = str(request.data.get("text", "")).strip()[:20000]
        if not text:
            return Response({"detail": gettext("Écrivez votre réponse.")}, status=status.HTTP_400_BAD_REQUEST)
        try:
            sub = submit_assignment(enrollment, lesson, text)
        except (LessonLocked, ValueError, AssignmentRequired) as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_409_CONFLICT)
        return Response(SubmissionSerializer(sub).data, status=status.HTTP_201_CREATED)


# ---------------------------------------------------------------- messagerie directe

from chat import services as chat_services  # noqa: E402
from chat.models import Conversation  # noqa: E402


def _conversation_data(conv, user):
    other = conv.other(user)
    last = conv.messages.last()
    return {
        "id": conv.pk, "course": {"id": conv.course_id, "title": conv.course.title},
        "other": {"id": other.pk, "username": other.username, "name": other.get_full_name() or other.username},
        "unread": conv.unread_for(user), "last_message_at": conv.last_message_at,
        "last": last.body[:120] if last else "",
    }


def _message_data(m):
    return {"id": m.pk, "sender": m.sender.username, "sender_id": m.sender_id, "body": m.body, "created_at": m.created_at}


class ConversationListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        convs = chat_services.conversations_for(request.user)
        return Response([_conversation_data(c, request.user) for c in convs])


class ConversationStartView(APIView):
    """POST /api/courses/<id>/conversation/ {student?} : ouvre le fil avec son professeur (ou son étudiant)."""
    permission_classes = [permissions.IsAuthenticated]


    def post(self, request, pk):
        course = get_object_or_404(Course, pk=pk)
        other = None
        if request.data.get("student"):
            from django.contrib.auth import get_user_model

            other = get_object_or_404(get_user_model(), pk=request.data["student"])
        try:
            conv = chat_services.open_conversation(request.user, course, other)
        except chat_services.ChatError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_403_FORBIDDEN)
        return Response(_conversation_data(conv, request.user), status=status.HTTP_201_CREATED)


class ConversationMessagesView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def _conv(self, request, pk):
        conv = get_object_or_404(Conversation.objects.select_related("course", "student", "teacher"), pk=pk)
        if not conv.is_member(request.user):
            from django.http import Http404

            raise Http404
        return conv

    def get(self, request, pk):
        conv = self._conv(request, pk)
        chat_services.mark_read(conv, request.user)
        items = conv.messages.select_related("sender")
        return Response({"conversation": _conversation_data(conv, request.user), "messages": [_message_data(m) for m in items],
                         "open": chat_services.can_chat(conv.student, conv.teacher, conv.course)})

    def post(self, request, pk):
        conv = self._conv(request, pk)
        try:
            msg = chat_services.send(conv, request.user, request.data.get("body"))
        except chat_services.ChatError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(_message_data(msg), status=status.HTTP_201_CREATED)


# ---------------------------------------------------------------- séances en direct

from datetime import timedelta as _td  # noqa: E402

from django.utils import timezone as _tz  # noqa: E402
from live import services as live_services  # noqa: E402
from live.models import LiveSession  # noqa: E402


def _session_data(s, user):
    booked = s.bookings.filter(user=user).exists()
    return {
        "id": s.pk, "title": s.title, "description": s.description, "kind": s.kind,
        "course": {"id": s.course_id, "title": s.course.title}, "teacher": str(s.teacher),
        "starts_at": s.starts_at, "duration_minutes": s.duration_minutes, "seats_left": s.seats_left(),
        "booked": booked, "open": s.is_open() and booked, "will_record": s.will_record,
        "join_url": live_services.room_url(s, user) if booked and s.is_open() else None,
    }


class LiveSessionListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        since = _tz.now() - _td(hours=4)
        out = []
        for e in Enrollment.objects.filter(user=request.user).select_related("course"):
            for s in LiveSession.objects.filter(course=e.course, cancelled=False, starts_at__gte=since).select_related("course", "teacher"):
                if live_services.can_attend(request.user, s):
                    out.append(_session_data(s, request.user))
        return Response(sorted(out, key=lambda d: d["starts_at"]))


class LiveSessionBookView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        session = get_object_or_404(LiveSession, pk=pk)
        try:
            live_services.book(request.user, session)
        except live_services.LiveError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(_session_data(session, request.user), status=status.HTTP_201_CREATED)

    def delete(self, request, pk):
        live_services.unbook(request.user, get_object_or_404(LiveSession, pk=pk))
        return Response(status=status.HTTP_204_NO_CONTENT)


# ---------------------------------------------------------------- notifications et push (mobile)

from notifications.models import Notification, PushToken  # noqa: E402
from notifications.push import valid_token  # noqa: E402


class PushTokenView(APIView):
    """POST {token, platform} enregistre l'appareil ; DELETE {token} le retire (déconnexion)."""
    permission_classes = [permissions.IsAuthenticated]


    def post(self, request):
        token = str(request.data.get("token", ""))
        if not valid_token(token):
            return Response({"detail": gettext("Jeton de notification invalide.")}, status=status.HTTP_400_BAD_REQUEST)
        code = (translation.get_language() or "")[:2]  # langue de l'application : courriels et notifications suivent
        if code in dict(settings.LANGUAGES) and request.user.language != code:
            request.user.language = code
            request.user.save(update_fields=["language"])
        PushToken.objects.update_or_create(
            token=token, defaults={"user": request.user, "platform": str(request.data.get("platform", ""))[:10]})
        return Response(status=status.HTTP_204_NO_CONTENT)

    def delete(self, request):
        PushToken.objects.filter(user=request.user, token=str(request.data.get("token", ""))).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class NotificationListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        items = Notification.objects.filter(user=request.user)[:50]
        return Response([{"id": n.pk, "title": n.title, "body": n.body, "url": n.url, "is_read": n.is_read,
                          "created_at": n.created_at} for n in items])

    def post(self, request):
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return Response(status=status.HTTP_204_NO_CONTENT)

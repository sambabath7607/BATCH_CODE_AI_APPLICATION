from django.utils.translation import gettext
import secrets

from django.conf import settings
from django.utils import translation
from django.views.decorators.http import require_POST
from django.views.i18n import set_language as django_set_language
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from analytics.logging import log_activity
from analytics.models import ActivityLog
from courses.models import Course
from learning.models import Enrollment, LessonProgress, QuizAttempt
from learning.badges import badge_cards, points, user_stats
from learning.services import next_lesson, progress_percent
from notifications.services import Msg, notify

from . import security
from .forms import ProfileForm, SignUpForm
from courses.utils import lesson_count


@require_POST
def set_language(request):
    """Change de langue (témoin + adresse traduite) et mémorise le choix pour les courriels et notifications."""
    # la page d'origine (`next`) indique la langue de départ : Django en a besoin pour traduire son adresse
    from urllib.parse import urlsplit
    origin = translation.get_language_from_path(urlsplit(request.POST.get("next", "")).path) or settings.LANGUAGE_CODE
    with translation.override(origin):
        response = django_set_language(request)
    code = request.POST.get("language", "")
    if request.user.is_authenticated and code in dict(settings.LANGUAGES) and request.user.language != code:
        request.user.language = code
        request.user.save(update_fields=["language"])
    return response


def signup(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        if security.rate_limited("signup", security.client_ip(request)):
            messages.error(request, security.too_many_requests_message())
            return render(request, "registration/signup.html", {"form": form})
        user = form.save()
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        log_activity(user, ActivityLog.Action.SIGNUP, role=user.role)
        from billing.services import _emit

        _emit("accounts.user.signup", {"username": user.username, "email": user.email}, user)
        notify(user, Msg("Bienvenue sur Batch Code IA"), Msg("Votre compte est prêt."), url="/compte/tableau-de-bord/")
        security.send_verification_email(user)
        messages.success(request, gettext("Bienvenue! Votre compte a été créé."))
        return redirect("accounts:dashboard")
    return render(request, "registration/signup.html", {"form": form})


@login_required
def dashboard(request):
    user = request.user
    if user.is_platform_admin and not user.is_instructor:
        return redirect("analytics:admin_dashboard")
    if user.is_instructor:
        return redirect("courses:instructor_dashboard")
    return student_dashboard(request)


def student_dashboard(request):
    user = request.user
    enrollments = list(Enrollment.objects.filter(user=user).select_related("course", "course__instructor"))
    cards = []
    for enrollment in enrollments:
        cards.append(
            {
                "enrollment": enrollment,
                "percent": progress_percent(enrollment),
                "next": next_lesson(enrollment),
            }
        )
    enrolled_ids = [e.course_id for e in enrollments]
    categories = {e.course.category_id for e in enrollments if e.course.category_id}
    suggestions = (
        Course.objects.filter(is_published=True)
        .exclude(pk__in=enrolled_ids)
        .exclude(instructor=user)
        .order_by("-created_at")
    )
    if categories:
        suggestions = suggestions.filter(category_id__in=categories)
    gam = user_stats(user)
    attempts = QuizAttempt.objects.filter(enrollment__user=user).select_related("quiz", "enrollment__course")[:5]
    return render(
        request,
        "accounts/student_dashboard.html",
        {
            "cards": cards,
            "suggestions": suggestions[:3],
            "attempts": attempts,
            "badges": badge_cards(user),
            "streak": gam["streak"],
            "points": points(gam),
            "stats": {
                "courses": len(enrollments),
                "lessons": LessonProgress.objects.filter(enrollment__user=user, completed=True).count(),
                "quizzes": QuizAttempt.objects.filter(enrollment__user=user, passed=True).values("quiz").distinct().count(),
                "certificates": sum(1 for e in enrollments if e.is_completed),
            },
        },
    )


@login_required
def profile(request):
    from .forms import ProfileDetailsForm
    from .models import Profile

    details, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, instance=request.user)
    details_form = ProfileDetailsForm(request.POST or None, request.FILES or None, instance=details)
    if request.method == "POST" and form.is_valid() and details_form.is_valid():
        form.save()
        details_form.save()
        messages.success(request, gettext("Profil mis à jour."))
        return redirect("accounts:profile")
    return render(request, "accounts/profile.html", {"form": form, "details_form": details_form})


def instructor_profile(request, username):
    """Page publique d'un professeur : présentation et cours publiés."""
    from django.contrib.auth import get_user_model

    teacher = get_object_or_404(get_user_model(), username=username, is_active=True)
    courses = (Course.objects.filter(instructor=teacher, is_published=True)
               .annotate(avg_rating=Avg("reviews__rating"), n_students=Count("enrollments", distinct=True)).annotate(n_lessons=lesson_count()))
    if not teacher.is_instructor or not courses:
        raise Http404
    return render(request, "accounts/instructor_profile.html", {
        "teacher": teacher, "courses": courses,
        "students": Enrollment.objects.filter(course__in=courses).values("user").distinct().count(),
    })


# ------------------------------------------------------------ connexion et 2FA

from django.contrib.auth import logout  # noqa: E402
from django.contrib.auth.views import LoginView, PasswordResetView  # noqa: E402
from django.http import HttpResponse  # noqa: E402
from django.utils import timezone  # noqa: E402
from django.utils.http import url_has_allowed_host_and_scheme  # noqa: E402
from django.views.decorators.http import require_POST  # noqa: E402

from .forms import PasswordConfirmForm, ThrottledAuthenticationForm, TotpCodeForm  # noqa: E402

BACKEND = "django.contrib.auth.backends.ModelBackend"
PENDING_2FA_SECONDS = 5 * 60


class ThrottledLoginView(LoginView):
    authentication_form = ThrottledAuthenticationForm

    def form_valid(self, form):
        user = form.get_user()
        security.clear_failures(user.get_username())
        if user.totp_enabled:
            self.request.session["pending_2fa"] = {
                "id": user.pk, "next": self.get_redirect_url(), "at": timezone.now().timestamp(),
            }
            return redirect("accounts:two_factor")
        return super().form_valid(form)


class ThrottledPasswordResetView(PasswordResetView):
    """« Mot de passe oublié » limité par adresse IP et par courriel (protège le quota d'envoi)."""

    def form_valid(self, form):
        if security.rate_limited("reset-ip", security.client_ip(self.request)) or security.rate_limited(
            "reset-email", form.cleaned_data["email"]
        ):
            messages.error(self.request, security.too_many_requests_message())
            return self.form_invalid(form)
        return super().form_valid(form)


def two_factor(request):
    """Deuxième étape de connexion : code de l'application d'authentification."""
    pending = request.session.get("pending_2fa")
    if not pending or timezone.now().timestamp() - pending["at"] > PENDING_2FA_SECONDS:
        request.session.pop("pending_2fa", None)
        return redirect("login")
    from django.contrib.auth import get_user_model

    user = get_object_or_404(get_user_model(), pk=pending["id"], is_active=True)
    form = TotpCodeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        ip = security.client_ip(request)
        if security.is_locked(user.get_username(), ip):
            form.add_error("code", gettext("Trop de tentatives. Réessayez dans %(lock_minutes)s minutes.") % {"lock_minutes": security.LOCK_MINUTES})
        elif security.verify_totp(user, form.cleaned_data["code"]):
            request.session.pop("pending_2fa", None)
            login(request, user, backend=BACKEND)
            target = pending.get("next") or ""
            if not url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}):
                target = "accounts:dashboard"
            return redirect(target)
        else:
            security.record_failure(user.get_username(), ip)
            form.add_error("code", gettext("Code invalide ou déjà utilisé."))
    return render(request, "registration/two_factor.html", {"form": form})


@login_required
def two_factor_setup(request):
    user = request.user
    if user.totp_enabled:
        return redirect("accounts:security")
    secret = request.session.get("totp_setup_secret")
    if not secret:
        secret = security.new_totp_secret()
        request.session["totp_setup_secret"] = secret
    form = TotpCodeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        counter = security.totp_counter_match(secret, form.cleaned_data["code"])
        if counter is None:
            form.add_error("code", gettext("Code incorrect. Vérifiez l'heure de votre téléphone et réessayez."))
        else:
            user.totp_secret, user.totp_enabled, user.totp_last_counter = secret, True, counter
            user.save(update_fields=["totp_secret", "totp_enabled", "totp_last_counter"])
            request.session.pop("totp_setup_secret", None)
            messages.success(request, gettext("Double authentification activée."))
            return redirect("accounts:security")
    spaced = " ".join(secret[i:i + 4] for i in range(0, len(secret), 4))
    return render(request, "accounts/two_factor_setup.html", {
        "form": form, "secret": spaced, "uri": security.otpauth_uri(user, secret),
    })


@login_required
def account_security(request):
    form = None
    if request.user.totp_enabled and request.method == "POST":
        form = PasswordConfirmForm(request.POST)
        code = request.POST.get("code", "")
        if form.is_valid() and request.user.check_password(form.cleaned_data["password"]) \
                and security.verify_totp(request.user, code):
            request.user.totp_enabled, request.user.totp_secret = False, ""
            request.user.save(update_fields=["totp_enabled", "totp_secret"])
            messages.success(request, gettext("Double authentification désactivée."))
            return redirect("accounts:security")
        messages.error(request, gettext("Mot de passe ou code incorrect."))
    return render(request, "accounts/security.html", {
        "form": form or PasswordConfirmForm(),
        "linked": set(request.user.social_accounts.values_list("provider", flat=True)),
    })


# --------------------------------------------------------- vérification du courriel

def verify_email(request, token):
    data = security.read_verification_token(token)
    from django.contrib.auth import get_user_model

    user = get_user_model().objects.filter(pk=data["id"], email=data["email"]).first() if data else None
    if user is None:
        messages.error(request, gettext("Ce lien de confirmation est invalide ou expiré."))
        return redirect("accounts:profile" if request.user.is_authenticated else "login")
    if not user.email_verified:
        user.email_verified = True
        user.save(update_fields=["email_verified"])
    messages.success(request, gettext("Courriel confirmé. Merci!"))
    return redirect("accounts:dashboard" if request.user.is_authenticated else "login")


@login_required
@require_POST
def resend_verification(request):
    if request.user.email_verified:
        messages.info(request, gettext("Votre courriel est déjà confirmé."))
    elif security.rate_limited("verify-email", f"user-{request.user.pk}"):
        messages.error(request, security.too_many_requests_message())
    else:
        security.send_verification_email(request.user)
        messages.success(request, gettext("Courriel de confirmation envoyé."))
    return redirect(request.POST.get("next") if request.POST.get("next", "").startswith("/") else "accounts:profile")


# ------------------------------------------------- export et suppression des données

@login_required
def export_data(request):
    """Toutes les données personnelles du compte, au format JSON."""
    import json

    u = request.user
    data = {
        "compte": {
            "nom_utilisateur": u.username, "courriel": u.email, "prenom": u.first_name, "nom": u.last_name,
            "role": u.role, "presentation": u.bio, "inscrit_le": u.date_joined.isoformat(),
            "courriel_verifie": u.email_verified, "double_authentification": u.totp_enabled,
            "classement_public": u.show_on_leaderboard,
        },
        "inscriptions": [
            {"cours": e.course.title, "inscrit_le": e.enrolled_at.isoformat(),
             "termine_le": e.completed_at.isoformat() if e.completed_at else None, "certificat": e.certificate_code}
            for e in u.enrollments.select_related("course")
        ],
        "progression": [
            {"cours": p.enrollment.course.title, "lecon": p.lesson.title, "terminee": p.completed,
             "secondes": p.seconds_spent}
            for p in LessonProgress.objects.filter(enrollment__user=u).select_related("lesson", "enrollment__course")
        ],
        "quiz": [
            {"quiz": a.quiz.title, "note": a.score, "reussi": a.passed}
            for a in QuizAttempt.objects.filter(enrollment__user=u).select_related("quiz")
        ],
        "questions": [{"cours": d.course.title, "titre": d.title, "texte": d.body} for d in u.discussions.select_related("course")],
        "reponses": [{"question": r.discussion.title, "texte": r.body} for r in u.replies.select_related("discussion")],
        "commandes": [
            {"numero": o.number, "statut": o.status, "total": str(o.total), "devise": o.currency,
             "date": o.created_at.isoformat(), "cours": [i.course.title for i in o.items.all()]}
            for o in u.orders.prefetch_related("items__course")
        ],
        "favoris": [w.course.title for w in u.wishlist.select_related("course")],
        "badges": [b.code for b in u.badges.all()],
        "notifications": [{"titre": n.title, "texte": n.body, "date": n.created_at.isoformat()} for n in u.notifications.all()],
    }
    from learning.models import Submission

    data["devoirs"] = [
        {"lecon": s.lesson.title, "reponse": s.text, "note": s.score, "commentaire": s.feedback}
        for s in Submission.objects.filter(enrollment__user=u).select_related("lesson")
    ]
    response = HttpResponse(json.dumps(data, ensure_ascii=False, indent=2), content_type="application/json; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="mes-donnees-batch-code-ia.json"'
    return response


@login_required
def delete_account(request):
    """Suppression : le compte est anonymisé (les factures sont conservées sans lien avec la personne)."""
    user = request.user
    blockers = []
    if user.courses_taught.filter(is_published=True).exists():
        blockers.append(gettext("Dépubliez d'abord vos cours (ils appartiennent à votre compte)."))
    if user.is_superuser or user.is_platform_admin:
        blockers.append(gettext("Un compte administrateur ne peut pas être supprimé ici."))
    form = PasswordConfirmForm(request.POST or None)
    if request.method == "POST" and not blockers and form.is_valid():
        if not user.check_password(form.cleaned_data["password"]):
            form.add_error("password", gettext("Mot de passe incorrect."))
        else:
            from pages.models import Subscriber

            Subscriber.objects.filter(email__iexact=user.email).delete()
            user.notifications.all().delete()
            user.wishlist.all().delete()
            user.refund_requests.filter(status="pending").delete()
            user.username = f"supprime-{user.pk}"
            user.email = f"supprime-{user.pk}@invalid.local"
            user.first_name = user.last_name = user.bio = ""
            user.is_active = False
            user.show_on_leaderboard = False
            user.totp_enabled, user.totp_secret = False, ""
            user.set_unusable_password()
            user.save()
            logout(request)
            messages.success(request, gettext("Votre compte a été supprimé."))
            return redirect("pages:home")
    return render(request, "accounts/delete_account.html", {"form": form, "blockers": blockers})


# ---------------------------------------------------------------- connexion Google / GitHub

def social_start(request, provider):
    from . import oauth

    if provider not in dict(oauth.enabled_providers()):
        raise Http404
    state, verifier, challenge = oauth.new_flow()
    request.session["oauth"] = {"provider": provider, "state": state, "verifier": verifier,
                                "next": request.GET.get("next", ""), "at": timezone.now().timestamp(),
                                "lang": translation.get_language() or ""}
    return redirect(oauth.authorize_url(provider, state, challenge))


def social_callback(request, provider):
    from django.contrib.auth import get_user_model
    from django.utils.http import url_has_allowed_host_and_scheme

    from . import oauth
    from .models import SocialAccount

    User = get_user_model()
    flow = request.session.pop("oauth", None)
    if flow and flow.get("lang") in dict(settings.LANGUAGES):  # le retour OAuth n'a pas de préfixe : on reprend la langue du départ
        translation.activate(flow["lang"])
        request.LANGUAGE_CODE = flow["lang"]
    fail = redirect("login")
    if provider not in dict(oauth.enabled_providers()):
        raise Http404
    if (not flow or flow["provider"] != provider or timezone.now().timestamp() - flow["at"] > 600
            or not secrets.compare_digest(flow["state"], request.GET.get("state", ""))):
        messages.error(request, gettext("La connexion a expiré ou est invalide. Réessayez."))
        return fail
    if request.GET.get("error") or not request.GET.get("code"):
        messages.error(request, gettext("La connexion a été annulée."))
        return fail
    try:
        profile = oauth.fetch_profile(provider, request.GET["code"], flow["verifier"])
    except oauth.OAuthError as exc:
        messages.error(request, str(exc))
        return fail

    target = flow.get("next") or ""
    if not url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}):
        target = "accounts:dashboard"

    link = SocialAccount.objects.select_related("user").filter(provider=provider, uid=profile["uid"]).first()
    if request.user.is_authenticated:  # liaison depuis « Sécurité »
        if link and link.user_id != request.user.pk:
            messages.error(request, gettext("Ce compte est déjà lié à un autre utilisateur."))
        else:
            SocialAccount.objects.get_or_create(provider=provider, uid=profile["uid"],
                                                defaults={"user": request.user, "email": profile["email"]})
            messages.success(request, gettext("%(provider)s est lié à votre compte.") % {"provider": oauth.PROVIDERS[provider]["label"]})
        return redirect("accounts:security")

    if link is None:
        if User.objects.filter(email__iexact=profile["email"]).exists():
            messages.error(request, gettext("Un compte existe déjà avec ce courriel. Connectez-vous avec votre mot de passe, "
                                    "puis liez %(provider)s dans « Sécurité ».") % {"provider": oauth.PROVIDERS[provider]["label"]})
            return fail
        user = User(username=oauth.unique_username(User, profile["email"]), email=profile["email"],
                    first_name=profile["name"][:150], role="student", email_verified=True)
        user.set_unusable_password()
        user.save()
        link = SocialAccount.objects.create(user=user, provider=provider, uid=profile["uid"], email=profile["email"])
        log_activity(user, ActivityLog.Action.SIGNUP, role=user.role, via=provider)
        notify(user, "Bienvenue sur Batch Code IA", "Votre compte est prêt.", url="/compte/tableau-de-bord/")
    user = link.user
    if not user.is_active:
        messages.error(request, gettext("Ce compte est désactivé."))
        return fail
    if user.totp_enabled:  # la double authentification reste exigée
        request.session["pending_2fa"] = {"id": user.pk, "next": target, "at": timezone.now().timestamp()}
        return redirect("accounts:two_factor")
    login(request, user, backend=BACKEND)
    return redirect(target)


@login_required
@require_POST
def social_unlink(request, provider):
    user = request.user
    if not user.has_usable_password() and user.social_accounts.count() <= 1:
        messages.error(request, gettext("Définissez d'abord un mot de passe (« Mot de passe oublié ») : c'est votre seul moyen de connexion."))
    else:
        user.social_accounts.filter(provider=provider).delete()
        messages.info(request, gettext("Compte délié."))
    return redirect("accounts:security")


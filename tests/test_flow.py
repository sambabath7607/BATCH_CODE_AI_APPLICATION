"""Tests du parcours complet : inscription, achat Stripe (simulé), accès, progression, quiz, IA, API."""
import json
from types import SimpleNamespace
from unittest import mock

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User
from ai_engine import services as ai
from ai_engine.services import AIUnavailable
from courses.models import Category, Course, Lesson, Module
from learning.models import Choice, Enrollment, LessonProgress, Question, Quiz
from marketplace.models import Order

PAID = override_settings(STRIPE_SECRET_KEY="sk_test_x", STRIPE_WEBHOOK_SECRET="whsec_x", PLATFORM_COMMISSION_PERCENT=20)


def make_course(instructor, price="50.00", published=True):
    course = Course.objects.create(
        instructor=instructor, title="Python pour débutants", price=price, is_published=published,
        category=Category.objects.get_or_create(name="Programmation")[0],
    )
    module = Module.objects.create(course=course, title="Bases", order=1)
    intro = Lesson.objects.create(module=module, title="Introduction", kind="text", content="Python est un langage.", order=1, is_preview=True)
    loops = Lesson.objects.create(module=module, title="Les boucles", kind="text", content="for et while.", order=2, prerequisite=intro)
    quiz_lesson = Lesson.objects.create(module=module, title="Quiz final", kind="quiz", order=3, prerequisite=loops)
    quiz = Quiz.objects.create(lesson=quiz_lesson, title="Quiz final", pass_mark=50)
    for n in range(2):
        q = Question.objects.create(quiz=quiz, text=f"Question {n}", order=n)
        Choice.objects.create(question=q, text="Bonne", is_correct=True)
        Choice.objects.create(question=q, text="Mauvaise", is_correct=False)
    return course, intro, loops, quiz_lesson, quiz


class Base(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user("prof", "prof@example.com", "pw-Solide-123", role="instructor")
        self.student = User.objects.create_user("eleve", "eleve@example.com", "pw-Solide-123")
        self.other = User.objects.create_user("autre", "autre@example.com", "pw-Solide-123")
        self.course, self.intro, self.loops, self.quiz_lesson, self.quiz = make_course(self.teacher)


class AccountsTests(TestCase):
    @override_settings(TEACHER_SIGNUP_ENABLED=True)
    def test_signup_cannot_grant_admin(self):
        data = {"username": "pirate", "email": "p@example.com", "password1": "Zx9-secret-pass", "password2": "Zx9-secret-pass", "role": "admin"}
        response = self.client.post(reverse("accounts:signup"), data)
        self.assertEqual(response.status_code, 200)  # formulaire invalide : rôle refusé
        self.assertFalse(User.objects.filter(username="pirate").exists())

    def test_signup_is_student_only_by_default(self):
        # inscription professeur désactivée : le choix du rôle est absent et un rôle forcé est ignoré
        self.assertNotContains(self.client.get(reverse("accounts:signup")), "Je veux enseigner")
        for role in ("instructor", "admin"):
            data = {"username": f"u_{role}", "email": f"{role}@example.com", "password1": "Zx9-secret-pass", "password2": "Zx9-secret-pass", "role": role}
            self.assertEqual(self.client.post(reverse("accounts:signup"), data).status_code, 302)
            self.client.logout()
            self.assertEqual(User.objects.get(username=f"u_{role}").role, "student")

    @override_settings(TEACHER_SIGNUP_ENABLED=True)
    def test_signup_student_and_instructor(self):
        for role in ("student", "instructor"):
            data = {"username": f"u_{role}", "email": f"{role}@example.com", "password1": "Zx9-secret-pass", "password2": "Zx9-secret-pass", "role": role}
            self.assertEqual(self.client.post(reverse("accounts:signup"), data).status_code, 302)
            self.client.logout()
            self.assertEqual(User.objects.get(username=f"u_{role}").role, role)

    def test_dashboard_routes_by_role(self):
        teacher = User.objects.create_user("t", "t@example.com", "pw-Solide-123", role="instructor")
        self.client.force_login(teacher)
        self.assertRedirects(self.client.get(reverse("accounts:dashboard")), reverse("courses:instructor_dashboard"))


class CatalogTests(Base):
    def test_draft_hidden_from_public(self):
        draft, *_ = make_course(self.teacher, published=False)
        draft.title = "Brouillon secret"
        draft.save()
        self.assertNotContains(self.client.get(reverse("courses:list")), "Brouillon secret")
        self.assertEqual(self.client.get(draft.get_absolute_url()).status_code, 404)

    def test_pages_render(self):
        self.assertContains(self.client.get(reverse("courses:list")), "Python pour débutants")
        self.assertContains(self.client.get(self.course.get_absolute_url()), "Acheter cette formation")

    def test_catalog_shows_three_courses_per_page_and_keeps_filters(self):
        for n in range(4):  # avec le cours de Base : 5 formations publiées → 2 pages
            course, *_ = make_course(self.teacher)
            course.title = f"Formation {n}"
            course.save()
        page1 = self.client.get(reverse("courses:list") + "?tri=recent")
        self.assertEqual(len(page1.context["page"].object_list), 3)
        self.assertEqual(page1.context["page"].paginator.num_pages, 2)
        self.assertContains(page1, "tri=recent&amp;page=2")  # le lien « Suivant » garde le tri choisi
        page2 = self.client.get(reverse("courses:list") + "?tri=recent&page=2")
        self.assertEqual(len(page2.context["page"].object_list), 2)


class PurchaseTests(Base):
    def _buy(self):
        self.client.force_login(self.student)
        with mock.patch("marketplace.services.stripe.checkout.Session.create") as create:
            create.return_value = SimpleNamespace(id="cs_test_1", url="https://checkout.stripe.test/pay")
            response = self.client.post(reverse("marketplace:buy", args=[self.course.pk]))
        return response, create

    @PAID
    def test_checkout_redirects_to_stripe_with_right_amount(self):
        response, create = self._buy()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "https://checkout.stripe.test/pay")
        line = create.call_args.kwargs["line_items"][0]
        self.assertEqual(line["price_data"]["unit_amount"], 5000)
        self.assertFalse(Enrollment.objects.filter(user=self.student).exists())  # pas d'accès avant paiement

    @PAID
    def test_success_requires_paid_session_then_enrolls_once(self):
        self._buy()
        order = Order.objects.get()
        url = reverse("marketplace:checkout_success") + "?session_id=cs_test_1"
        with mock.patch("marketplace.services.stripe.checkout.Session.retrieve") as retrieve:
            retrieve.return_value = SimpleNamespace(payment_status="unpaid", payment_intent=None)
            self.client.get(url)
            self.assertFalse(Enrollment.objects.exists())
            retrieve.return_value = SimpleNamespace(payment_status="paid", payment_intent="pi_1")
            self.client.get(url)
            self.client.get(url)  # rejouer l'URL ne duplique rien
        order.refresh_from_db()
        self.assertEqual(order.status, "paid")
        self.assertEqual(Enrollment.objects.filter(user=self.student).count(), 1)
        item = order.items.get()
        self.assertEqual((str(item.platform_fee), str(item.instructor_earning)), ("10.00", "40.00"))

    @PAID
    def test_cannot_confirm_someone_elses_order(self):
        self._buy()
        self.client.force_login(self.other)
        response = self.client.get(reverse("marketplace:checkout_success") + "?session_id=cs_test_1")
        self.assertEqual(response.status_code, 404)

    @PAID
    def test_webhook_signature_checked(self):
        self._buy()
        self.client.logout()
        bad = self.client.post(reverse("marketplace:stripe_webhook"), data="{}", content_type="application/json", HTTP_STRIPE_SIGNATURE="x")
        self.assertEqual(bad.status_code, 400)
        order = Order.objects.get()
        event = {"type": "checkout.session.completed", "data": {"object": {"id": "cs_test_1", "payment_status": "paid", "metadata": {"order_id": str(order.pk)}}}}
        with mock.patch("marketplace.views.construct_webhook_event", return_value=event):
            ok = self.client.post(reverse("marketplace:stripe_webhook"), data="{}", content_type="application/json", HTTP_STRIPE_SIGNATURE="x")
        self.assertEqual(ok.status_code, 200)
        order.refresh_from_db()
        self.assertEqual(order.status, "paid")

    def test_unconfigured_payment_fails_cleanly(self):
        self.client.force_login(self.student)
        response = self.client.post(reverse("marketplace:buy", args=[self.course.pk]), follow=True)
        self.assertContains(response, "pas configuré")
        self.assertFalse(Enrollment.objects.exists())

    def test_free_course_enrolls_immediately(self):
        free, *_ = make_course(self.teacher, price="0.00")
        free.title = "Cours gratuit"
        free.save()
        self.client.force_login(self.student)
        self.client.post(reverse("marketplace:buy", args=[free.pk]))
        self.assertTrue(Enrollment.objects.filter(user=self.student, course=free).exists())

    def test_instructor_cannot_buy_own_course(self):
        self.client.force_login(self.teacher)
        self.client.post(reverse("marketplace:buy", args=[self.course.pk]))
        self.assertFalse(Order.objects.exists())

    def test_anonymous_buy_redirects_to_login(self):
        response = self.client.post(reverse("marketplace:buy", args=[self.course.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/compte/login/", response["Location"])
        self.assertFalse(Order.objects.exists())


class AccessTests(Base):
    def test_paid_lesson_hidden_but_preview_open(self):
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(self.intro.get_absolute_url()).status_code, 200)  # aperçu gratuit
        self.assertEqual(self.client.get(self.loops.get_absolute_url()).status_code, 302)  # payant

    def test_api_lesson_protected(self):
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse("api-lesson", args=[self.loops.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse("api-lesson", args=[self.intro.pk])).status_code, 200)

    def test_pdf_download_protected(self):
        pdf = Lesson.objects.create(module=self.intro.module, title="Fiche", kind="pdf", order=9, pdf_file=SimpleUploadedFile("f.pdf", b"%PDF-1.4"))
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse("learning:lesson_pdf", args=[pdf.pk])).status_code, 404)
        Enrollment.objects.create(user=self.other, course=self.course)
        self.assertEqual(self.client.get(reverse("learning:lesson_pdf", args=[pdf.pk])).status_code, 200)

    def test_instructor_cannot_edit_foreign_course(self):
        rival = User.objects.create_user("rival", "r@example.com", "pw-Solide-123", role="instructor")
        self.client.force_login(rival)
        self.assertEqual(self.client.get(reverse("courses:course_edit", args=[self.course.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse("courses:course_publish", args=[self.course.pk])).status_code, 403)

    def test_student_blocked_from_instructor_area(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse("courses:instructor_dashboard")).status_code, 403)
        self.assertEqual(self.client.get(reverse("analytics:admin_dashboard")).status_code, 403)

    def test_review_requires_enrollment(self):
        self.client.force_login(self.other)
        self.client.post(reverse("courses:review", args=[self.course.slug]), {"rating": 5, "comment": "top"})
        self.assertEqual(self.course.reviews.count(), 0)
        Enrollment.objects.create(user=self.other, course=self.course)
        self.client.post(reverse("courses:review", args=[self.course.slug]), {"rating": 5, "comment": "top"})
        self.assertEqual(self.course.reviews.count(), 1)


class LearningTests(Base):
    def setUp(self):
        super().setUp()
        self.enrollment = Enrollment.objects.create(user=self.student, course=self.course)
        self.client.force_login(self.student)

    def test_prerequisite_locks_lesson(self):
        response = self.client.get(self.loops.get_absolute_url())
        self.assertEqual(response.status_code, 302)  # « Introduction » pas terminée
        self.client.post(reverse("learning:lesson_complete", args=[self.course.slug, self.loops.pk]))
        self.assertFalse(self.enrollment.progress.filter(lesson=self.loops, completed=True).exists())

    def test_full_course_to_certificate(self):
        self.client.post(reverse("learning:lesson_complete", args=[self.course.slug, self.intro.pk]), {"seconds": 90})
        self.assertEqual(self.client.get(self.loops.get_absolute_url()).status_code, 200)
        self.client.post(reverse("learning:lesson_complete", args=[self.course.slug, self.loops.pk]))
        # un quiz ne se termine pas à la main
        self.client.post(reverse("learning:lesson_complete", args=[self.course.slug, self.quiz_lesson.pk]))
        self.assertFalse(self.enrollment.progress.filter(lesson=self.quiz_lesson, completed=True).exists())
        data = {f"q{q.pk}": q.choices.get(is_correct=True).pk for q in self.quiz.questions.all()}
        response = self.client.post(reverse("learning:quiz_submit", args=[self.course.slug, self.quiz_lesson.pk]), data)
        self.assertEqual(response.status_code, 302)
        self.enrollment.refresh_from_db()
        self.assertTrue(self.enrollment.is_completed)
        self.assertTrue(self.enrollment.certificate_code)
        self.assertContains(self.client.get(reverse("learning:certificate", args=[self.course.slug])), self.enrollment.certificate_code)

    def test_failed_quiz_does_not_complete(self):
        self.client.post(reverse("learning:lesson_complete", args=[self.course.slug, self.intro.pk]))
        self.client.post(reverse("learning:lesson_complete", args=[self.course.slug, self.loops.pk]))
        data = {f"q{q.pk}": q.choices.get(is_correct=False).pk for q in self.quiz.questions.all()}
        self.client.post(reverse("learning:quiz_submit", args=[self.course.slug, self.quiz_lesson.pk]), data)
        attempt = self.enrollment.quiz_attempts.get()
        self.assertEqual((attempt.score, attempt.passed), (0, False))
        self.assertFalse(self.enrollment.progress.filter(lesson=self.quiz_lesson, completed=True).exists())

    def test_quiz_ignores_foreign_choice_ids(self):
        other_q = Question.objects.create(quiz=self.quiz, text="Autre", order=9)
        Choice.objects.create(question=other_q, text="x", is_correct=True)
        first = self.quiz.questions.first()
        foreign = other_q.choices.first().pk
        from learning.services import grade_quiz
        attempt = grade_quiz(self.enrollment, self.quiz, {first.pk: foreign})
        self.assertEqual(attempt.answers[str(first.pk)], None)

    def test_api_quiz_hides_answers(self):
        body = self.client.get(reverse("api-quiz", args=[self.quiz_lesson.pk])).json()
        self.assertNotIn("is_correct", json.dumps(body))


class ApiTests(Base):
    def test_catalog_only_published(self):
        make_course(self.teacher, published=False)
        data = self.client.get("/api/courses/").json()
        self.assertEqual(data["count"], 1)

    def test_student_cannot_use_instructor_api(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get("/api/instructor/courses/").status_code, 403)

    def test_instructor_sees_only_own(self):
        rival = User.objects.create_user("rival", "r@example.com", "pw-Solide-123", role="instructor")
        make_course(rival)
        self.client.force_login(self.teacher)
        self.assertEqual(self.client.get("/api/instructor/courses/").json()["count"], 1)


class AITests(Base):
    @override_settings(ANTHROPIC_API_KEY="")
    def test_not_configured_message(self):
        with self.assertRaisesMessage(AIUnavailable, "ANTHROPIC_API_KEY"):
            ai.tutor_answer(self.student, self.intro, "Qu'est-ce que Python ?")

    @override_settings(ANTHROPIC_API_KEY="test")
    def test_generate_quiz_validates_model_output(self):
        payload = json.dumps([
            {"text": "Valide ?", "choices": ["a", "b", "c"], "correct": 1, "explanation": "parce que"},
            {"text": "Indice hors limites", "choices": ["a", "b"], "correct": 7},
            {"text": "Un seul choix", "choices": ["a"], "correct": 0},
        ])
        fake = mock.Mock()
        fake.messages.create.return_value = SimpleNamespace(content=[SimpleNamespace(type="text", text=f"```json\n{payload}\n```")])
        with mock.patch("ai_engine.services.anthropic.Anthropic", return_value=fake):
            questions = ai.generate_quiz(self.teacher, self.quiz_lesson, 5)
        self.assertEqual(len(questions), 1)
        self.assertEqual(questions[0]["correct"], 1)
        kwargs = fake.messages.create.call_args.kwargs
        self.assertEqual(kwargs["model"], "claude-sonnet-5-5")
        self.assertIn("<cours", kwargs["messages"][0]["content"])

    @override_settings(ANTHROPIC_API_KEY="test")
    def test_recommendation_ids_are_filtered(self):
        other, *_ = make_course(self.teacher)
        payload = json.dumps([{"id": other.pk, "reason": "utile"}, {"id": 99999, "reason": "inventé"}])
        fake = mock.Mock()
        fake.messages.create.return_value = SimpleNamespace(content=[SimpleNamespace(type="text", text=payload)])
        with mock.patch("ai_engine.services.anthropic.Anthropic", return_value=fake):
            picks = ai.recommend_courses(self.student)
        self.assertTrue(all(p["course"].pk != 99999 for p in picks))

    @override_settings(ANTHROPIC_API_KEY="test")
    def test_daily_quota(self):
        from analytics.models import ActivityLog
        ActivityLog.objects.bulk_create(ActivityLog(user=self.student, action="ai_request") for _ in range(ai.DAILY_LIMIT))
        with self.assertRaisesMessage(AIUnavailable, "Limite quotidienne"):
            ai.ask(self.student, "tutor", "bonjour")

    def test_tutor_endpoint_requires_access(self):
        self.client.force_login(self.other)
        response = self.client.post(reverse("ai:tutor", args=[self.loops.pk]), {"question": "?"})
        self.assertEqual(response.status_code, 403)

    @override_settings(ANTHROPIC_API_KEY="")
    def test_recommendations_page_falls_back_without_ai(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse("ai:recommendations")).status_code, 200)
        self.assertContains(self.client.post(reverse("ai:recommendations")), "ANTHROPIC_API_KEY")


class CodeEditorTests(Base):
    def setUp(self):
        super().setUp()
        self.exercise = Lesson.objects.create(
            module=self.intro.module, title="Exercice", kind="code", order=9, code_language="python",
            content="Affichez 1.", starter_code="print(0)", expected_output="1", is_preview=True,
        )

    def test_playground_is_public(self):
        response = self.client.get(reverse("pages:playground"))
        self.assertContains(response, "Atelier de code")
        self.assertContains(response, 'data-lang-select')
        self.assertContains(response, "codelab.js")

    def test_exercise_page_renders_editor_with_starter(self):
        self.client.force_login(self.other)
        response = self.client.get(self.exercise.get_absolute_url())
        self.assertContains(response, 'class="codelab"')
        self.assertContains(response, "print(0)")
        self.assertContains(response, 'data-expected="1"')

    def test_exercise_hidden_without_access(self):
        self.exercise.is_preview = False
        self.exercise.save()
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(self.exercise.get_absolute_url()).status_code, 302)

    def test_instructor_can_create_code_lesson(self):
        self.client.force_login(self.teacher)
        url = reverse("courses:lesson_create", args=[self.course.pk])
        base = {"module": self.intro.module.pk, "title": "Nouveau", "kind": "code", "order": 5, "code_language": "javascript"}
        missing = self.client.post(url, base)
        self.assertEqual(missing.status_code, 200)  # consignes obligatoires
        ok = self.client.post(url, {**base, "content": "Affichez bonjour.", "starter_code": "console.log('x')", "expected_output": "x"})
        self.assertEqual(ok.status_code, 302)
        self.assertTrue(Lesson.objects.filter(title="Nouveau", kind="code", code_language="javascript").exists())

    def test_code_lesson_can_be_completed(self):
        Enrollment.objects.create(user=self.student, course=self.course)
        self.client.force_login(self.student)
        self.client.post(reverse("learning:lesson_complete", args=[self.course.slug, self.exercise.pk]), {"seconds": "5"})
        self.assertTrue(LessonProgress.objects.filter(lesson=self.exercise, completed=True).exists())

    @override_settings(ANTHROPIC_API_KEY="test")
    def test_tutor_receives_student_code_as_data(self):
        fake = mock.Mock()
        fake.messages.create.return_value = SimpleNamespace(content=[SimpleNamespace(type="text", text="Regardez la ligne 1.")])
        with mock.patch("ai_engine.services.anthropic.Anthropic", return_value=fake):
            ai.tutor_answer(self.student, self.exercise, "Pourquoi ça plante ?", code="print(1/0)")
        prompt = fake.messages.create.call_args.kwargs["messages"][0]["content"]
        self.assertIn("<code_etudiant", prompt)
        self.assertIn("print(1/0)", prompt)


class CodeLanguagesTests(Base):
    def test_playground_offers_every_language(self):
        response = self.client.get(reverse("pages:playground"))
        for value in ("python", "javascript", "html", "css", "sql"):
            self.assertContains(response, f'value="{value}"')
        self.assertContains(response, "vendor/sqljs/")

    def test_sqljs_files_are_shipped(self):
        from django.contrib.staticfiles import finders
        for name in ("sql-wasm.js", "sql-wasm.wasm", "LICENSE-sqljs.txt"):
            self.assertIsNotNone(finders.find(f"vendor/sqljs/{name}"), name)
        for name in ("js/codelab.js", "js/hero3d.js"):
            self.assertIsNotNone(finders.find(name), name)

    def test_sql_and_css_lessons_expose_their_context(self):
        sql = Lesson.objects.create(
            module=self.intro.module, title="SQL", kind="code", order=7, code_language="sql", is_preview=True,
            content="Listez.", starter_code="SELECT 1;", code_context="CREATE TABLE t(a);",
        )
        self.client.force_login(self.other)
        page = self.client.get(sql.get_absolute_url())
        self.assertContains(page, "CREATE TABLE t(a);")
        self.assertContains(page, "SQL (SQLite)")

    def test_instructor_can_create_css_lesson_with_context(self):
        self.client.force_login(self.teacher)
        url = reverse("courses:lesson_create", args=[self.course.pk])
        response = self.client.post(url, {
            "module": self.intro.module.pk, "title": "CSS", "kind": "code", "order": 8, "code_language": "css",
            "content": "Colorez le titre.", "starter_code": "h1 { color: red; }", "code_context": "<h1>Salut</h1>",
        })
        self.assertEqual(response.status_code, 302)
        lesson = Lesson.objects.get(title="CSS")
        self.assertEqual((lesson.code_language, lesson.code_context), ("css", "<h1>Salut</h1>"))

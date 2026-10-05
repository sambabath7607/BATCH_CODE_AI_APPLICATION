"""Chaque page doit s'afficher sans erreur de template pour le bon rôle."""
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from analytics.models import ActivityLog
from learning.models import Enrollment
from marketplace.models import Order, OrderItem
from notifications.models import Notification

from .test_flow import make_course


class SmokeTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user("prof", "prof@example.com", "pw-Solide-123", role="instructor")
        self.student = User.objects.create_user("eleve", "eleve@example.com", "pw-Solide-123")
        self.admin = User.objects.create_user("chef", "chef@example.com", "pw-Solide-123", role="admin")
        self.course, self.intro, self.loops, self.quiz_lesson, self.quiz = make_course(self.teacher)
        order = Order.objects.create(user=self.student, status="paid", total=50, currency="cad")
        item = OrderItem.objects.create(order=order, course=self.course, price=50, platform_fee=10, instructor_earning=40)
        self.enrollment = Enrollment.objects.create(user=self.student, course=self.course, order_item=item)
        Notification.objects.create(user=self.student, title="Test", body="corps")
        ActivityLog.objects.create(user=self.student, action="open_lesson", course=self.course)
        self.order = order

    def assert_ok(self, url):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, f"{url} → {response.status_code}")

    def test_public_pages(self):
        for url in [
            "/", reverse("pages:home"), reverse("pages:about"), reverse("pages:projects"), reverse("pages:resources"),
            reverse("courses:list"), reverse("courses:list") + "?q=python&tri=rating&gratuit=1",
            self.course.get_absolute_url(),
            reverse("login"), reverse("accounts:signup"), self.intro.get_absolute_url(),
        ]:
            self.assert_ok(url)

    def test_student_pages(self):
        self.client.force_login(self.student)
        for url in [
            reverse("accounts:dashboard"), reverse("accounts:profile"), reverse("learning:my_courses"),
            reverse("learning:course_home", args=[self.course.slug]), self.intro.get_absolute_url(),
            reverse("marketplace:orders"), reverse("marketplace:invoice", args=[self.order.pk]),
            reverse("notifications:list"), reverse("ai:recommendations"), self.course.get_absolute_url(),
        ]:
            self.assert_ok(url)

    def test_quiz_pages(self):
        from learning.services import grade_quiz

        self.client.force_login(self.student)
        for lesson in (self.intro, self.loops):
            self.client.post(reverse("learning:lesson_complete", args=[self.course.slug, lesson.pk]))
        self.assert_ok(self.quiz_lesson.get_absolute_url())
        attempt = grade_quiz(self.enrollment, self.quiz, {})
        self.assert_ok(reverse("learning:quiz_result", args=[self.course.slug, attempt.pk]))

    def test_certificate_pages(self):
        self.enrollment.issue_certificate()
        self.client.force_login(self.student)
        self.assert_ok(reverse("learning:certificate", args=[self.course.slug]))
        self.assert_ok(reverse("learning:certificate_verify", args=[self.enrollment.certificate_code]))

    def test_instructor_pages(self):
        self.client.force_login(self.teacher)
        for url in [
            reverse("courses:instructor_dashboard"), reverse("courses:instructor_earnings"),
            reverse("courses:course_create"), reverse("courses:course_edit", args=[self.course.pk]),
            reverse("courses:lesson_create", args=[self.course.pk]), reverse("courses:lesson_edit", args=[self.intro.pk]),
            reverse("courses:quiz_edit", args=[self.quiz_lesson.pk]), reverse("courses:course_students", args=[self.course.pk]),
        ]:
            self.assert_ok(url)

    def test_admin_pages(self):
        self.client.force_login(self.admin)
        self.assert_ok(reverse("analytics:admin_dashboard"))
        self.assert_ok(reverse("notifications:list"))

    def test_instructor_creates_content_through_forms(self):
        self.client.force_login(self.teacher)
        response = self.client.post(
            reverse("courses:course_create"),
            {"title": "Nouveau cours", "subtitle": "", "level": "beginner", "price": "25.00", "description": "desc"},
        )
        self.assertEqual(response.status_code, 302)
        from courses.models import Course
        course = Course.objects.get(title="Nouveau cours")
        self.assertEqual(course.instructor, self.teacher)
        self.assertFalse(course.is_published)
        self.client.post(reverse("courses:module_add", args=[course.pk]), {"title": "M1", "order": 1, "is_required": "on"})
        module = course.modules.get()
        self.client.post(
            reverse("courses:lesson_create", args=[course.pk]),
            {"module": module.pk, "title": "L1", "kind": "text", "order": 1, "content": "Texte"},
        )
        self.assertEqual(course.lesson_count, 1)
        self.client.post(reverse("courses:course_publish", args=[course.pk]))
        course.refresh_from_db()
        self.assertTrue(course.is_published)

    def test_cannot_publish_empty_course(self):
        from courses.models import Course
        self.client.force_login(self.teacher)
        empty = Course.objects.create(instructor=self.teacher, title="Vide", price=0)
        self.client.post(reverse("courses:course_publish", args=[empty.pk]))
        empty.refresh_from_db()
        self.assertFalse(empty.is_published)

    def test_price_between_zero_and_one_rejected(self):
        self.client.force_login(self.teacher)
        response = self.client.post(
            reverse("courses:course_create"),
            {"title": "Trop bas", "level": "beginner", "price": "0.50", "description": ""},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "minimum")


class HomePageTests(TestCase):
    def test_home_structure_matches_design(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        for text in ("Apprenez. Codez.", "Innovez", "Découvrir les formations", "Explorer les ressources", "Se connecter",
                     "Accueil", "Formations", "Projets", "Ressources", "À propos"):
            self.assertContains(response, text)

    def test_home_lists_published_courses_only(self):
        teacher = User.objects.create_user("prof", "prof@example.com", "pw-Solide-123", role="instructor")
        make_course(teacher, published=True)
        hidden, *_ = make_course(teacher, published=False)
        hidden.title = "Cours caché"
        hidden.save()
        response = self.client.get("/")
        self.assertContains(response, "Python pour débutants")
        self.assertNotContains(response, "Cours caché")

    def test_projects_page_lists_only_project_courses(self):
        teacher = User.objects.create_user("prof", "prof@example.com", "pw-Solide-123", role="instructor")
        course, *_ = make_course(teacher)
        course.title = "Construire un projet web"
        course.save()
        other, *_ = make_course(teacher)
        other.title = "Théorie pure"
        other.save()
        response = self.client.get(reverse("pages:projects"))
        self.assertContains(response, "Construire un projet web")
        self.assertNotContains(response, "Théorie pure")

    def test_logout_returns_to_home(self):
        user = User.objects.create_user("eleve", "eleve@example.com", "pw-Solide-123")
        self.client.force_login(user)
        self.assertRedirects(self.client.post(reverse("logout")), reverse("pages:home"))


class YouTubeLinkTests(TestCase):
    def test_channel_link_in_footer_and_about(self):
        for name in ("pages:home", "pages:about"):
            self.assertContains(self.client.get(reverse(name)), "https://www.youtube.com/@batchcodeia")


class Lot1PagesTests(TestCase):
    def test_legal_and_info_pages(self):
        for name in ("pages:terms", "pages:privacy", "pages:refund_policy", "pages:faq", "pages:contact", "pages:offline"):
            r = self.client.get(reverse(name))
            self.assertEqual(r.status_code, 200, name)

    def test_contact_saves_and_honeypot(self):
        from pages.models import ContactMessage
        data = {"name": "A", "email": "a@b.co", "subject": "Hi", "message": "Bonjour tout le monde"}
        r = self.client.post(reverse("pages:contact"), data)
        self.assertEqual(r.status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.client.post(reverse("pages:contact"), {**data, "website": "http://spam"})
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_newsletter_subscribe_unsubscribe(self):
        from django.core import signing
        from pages.models import Subscriber
        self.client.post(reverse("pages:newsletter"), {"email": "n@x.co"})
        self.client.post(reverse("pages:newsletter"), {"email": "n@x.co"})
        self.assertEqual(Subscriber.objects.count(), 1)
        tok = signing.dumps("n@x.co", salt="newsletter-unsubscribe")
        self.client.get(reverse("pages:newsletter_unsubscribe", args=[tok]))
        self.assertFalse(Subscriber.objects.get().active)
        self.assertEqual(self.client.get(reverse("pages:newsletter_unsubscribe", args=["bad"])).status_code, 302)

    def test_seo_and_pwa_endpoints(self):
        self.assertIn("Sitemap", self.client.get("/robots.txt").content.decode())
        self.assertEqual(self.client.get("/sitemap.xml").status_code, 200)
        self.assertEqual(self.client.get("/manifest.webmanifest").status_code, 200)
        sw = self.client.get("/sw.js")
        self.assertEqual(sw.status_code, 200)
        self.assertIn("javascript", sw["Content-Type"])
        self.assertContains(self.client.get("/"), "cookie")


class ThemeToggleTests(TestCase):
    def test_home_has_theme_toggle_and_lazy_3d(self):
        html = self.client.get("/").content.decode()
        self.assertIn('id="theme-toggle"', html)
        self.assertIn('data-theme', html)  # script d'initialisation du thème
        # la scène 3D est chargée après l'affichage (pas de balise <script src=hero3d.js defer>) et a une image d'attente
        self.assertNotIn('hero3d.js" defer', html)
        self.assertIn("hero-poster.webp", html)
        self.assertIn("clay-card", html)  # cadres flottants à côté de l'animation

    def test_clay_style_only_on_home(self):
        self.assertIn('class="is-home"', self.client.get("/").content.decode())
        self.assertNotIn("is-home", self.client.get(reverse("courses:list")).content.decode())


class CodeBackgroundTests(TestCase):
    def test_code_background_on_all_pages(self):
        for name in ("pages:home", "courses:list"):
            html = self.client.get(reverse(name)).content.decode()
            self.assertIn('id="code-bg"', html)
            self.assertIn("codebg.js", html)

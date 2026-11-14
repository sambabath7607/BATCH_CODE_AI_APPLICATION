"""Pages de la plateforme : divisions, catalogue Batch Software, design system, (complété au fil des phases)."""
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from catalog.models import Product, ProductCategory, ProductFeature


class DivisionNavigationTests(TestCase):
    def test_home_shows_four_divisions(self):
        r = self.client.get("/")
        for name in ("Batch AI", "Batch Software", "Batch Automation", "Batch Academy"):
            self.assertContains(r, name)

    def test_design_system_page(self):
        r = self.client.get(reverse("core:design_system"))
        self.assertContains(r, "Design system")
        self.assertContains(r, 'name="robots" content="noindex"')

    def test_skip_link_and_mobile_menu(self):
        r = self.client.get("/")
        self.assertContains(r, 'class="skip-link"')
        self.assertContains(r, 'id="nav-toggle"')


class CatalogTests(TestCase):
    def setUp(self):
        cat = ProductCategory.objects.create(name="Outils vidéo")
        self.live = Product.objects.create(name="YouTube Uploader", product_type=Product.Type.API, category=cat,
                                           status=Product.Status.LIVE, tagline="Publier sur YouTube", price_from=Decimal("19"),
                                           is_featured=True)
        ProductFeature.objects.create(product=self.live, title="Connecteur MCP")
        self.draft = Product.objects.create(name="Projet secret", status=Product.Status.DRAFT)

    def test_slug_is_generated_and_unique(self):
        other = Product.objects.create(name="YouTube Uploader")
        self.assertEqual(self.live.slug, "youtube-uploader")
        self.assertEqual(other.slug, "youtube-uploader-2")

    def test_home_and_list_show_only_public_products(self):
        for url in (reverse("catalog:home"), reverse("catalog:products")):
            r = self.client.get(url)
            self.assertContains(r, "YouTube Uploader")
            self.assertNotContains(r, "Projet secret")

    def test_filters(self):
        r = self.client.get(reverse("catalog:products"), {"type": "saas"})
        self.assertNotContains(r, "YouTube Uploader")
        r = self.client.get(reverse("catalog:products"), {"q": "youtube"})
        self.assertContains(r, "YouTube Uploader")
        r = self.client.get(reverse("catalog:products"), {"categorie": "outils-video"})
        self.assertContains(r, "YouTube Uploader")

    def test_detail_with_structured_data(self):
        r = self.client.get(self.live.get_absolute_url())
        self.assertContains(r, "Connecteur MCP")
        self.assertContains(r, '"@type": "SoftwareApplication"')
        self.assertContains(r, 'data-division="software"')

    def test_draft_hidden_except_for_staff(self):
        self.assertEqual(self.client.get(self.draft.get_absolute_url()).status_code, 404)
        staff = User.objects.create_user("equipe", "equipe@x.co", "pw-Solide-123", role="staff")
        self.client.force_login(staff)
        self.assertEqual(self.client.get(self.draft.get_absolute_url()).status_code, 200)

    def test_detail_query_count_is_bounded(self):
        for i in range(5):
            ProductFeature.objects.create(product=self.live, title=f"F{i}")
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        with CaptureQueriesContext(connection) as ctx:
            self.client.get(self.live.get_absolute_url())
        self.assertLessEqual(len(ctx.captured_queries), 8)  # nombre fixe, quel que soit le nombre de fonctionnalités


class DashboardAndSupportTests(TestCase):
    def setUp(self):
        from billing.models import Invoice, Payment, Subscription, SubscriptionPlan

        self.user = User.objects.create_user("client", "client@x.co", "pw-Solide-123")
        plan = SubscriptionPlan.objects.create(name="Pro", division="software", price=Decimal("49"))
        Subscription.objects.create(user=self.user, plan=plan, status="active", stripe_subscription_id="sub_dash")
        payment = Payment.objects.create(user=self.user, kind="subscription", amount=Decimal("49"), provider_reference="in_dash",
                                         description="Abonnement : Pro")
        Invoice.objects.create(number="FAC-2026-000001", user=self.user, payment=payment, subtotal=Decimal("49"), total=Decimal("49"))

    def test_pages_require_login(self):
        for name in ("dashboard:home", "dashboard:billing", "dashboard:orders", "dashboard:subscriptions", "dashboard:client",
                     "dashboard:client_products", "dashboard:client_invoices", "support:list"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 302, name)

    def test_dashboard_pages(self):
        self.client.force_login(self.user)
        self.assertContains(self.client.get(reverse("dashboard:home")), "Pro")
        self.assertContains(self.client.get(reverse("dashboard:subscriptions")), "Annuler l")
        self.assertContains(self.client.get(reverse("dashboard:billing")), "FAC-2026-000001")
        self.assertContains(self.client.get(reverse("dashboard:client_invoices")), "FAC-2026-000001")
        self.assertEqual(self.client.get(reverse("dashboard:client")).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard:client_products")).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard:orders")).status_code, 200)
        self.assertRedirects(self.client.get(reverse("dashboard:profile")), reverse("accounts:profile"))
        self.assertRedirects(self.client.get(reverse("dashboard:notifications")), reverse("notifications:list"))

    def test_other_users_data_not_shown(self):
        other = User.objects.create_user("autre", "autre@x.co", "pw-Solide-123")
        self.client.force_login(other)
        self.assertNotContains(self.client.get(reverse("dashboard:billing")), "FAC-2026-000001")

    def test_support_ticket_flow(self):
        from django.core import mail
        from django.test import override_settings

        from support.models import SupportTicket

        self.client.force_login(self.user)
        with override_settings(SALES_EMAIL="support@x.co"):
            r = self.client.post(reverse("support:new"), {"subject": "Facture", "category": "billing", "body": "Où est ma facture ?"})
        ticket = SupportTicket.objects.get()
        self.assertRedirects(r, ticket.get_absolute_url())
        self.assertTrue(any("Support" in m.subject for m in mail.outbox))
        staff = User.objects.create_user("equipe", "equipe@x.co", "pw-Solide-123", role="staff")
        self.client.force_login(staff)
        self.client.post(ticket.get_absolute_url(), {"body": "Dans votre espace client."})
        ticket.refresh_from_db()
        self.assertEqual(ticket.status, "answered")
        self.assertTrue(self.user.notifications.filter(title__icontains="support").exists())
        intruder = User.objects.create_user("intrus", "intrus@x.co", "pw-Solide-123")
        self.client.force_login(intruder)
        self.assertEqual(self.client.get(ticket.get_absolute_url()).status_code, 404)
        self.client.force_login(self.user)
        self.client.post(reverse("support:close", args=[ticket.pk]))
        ticket.refresh_from_db()
        self.assertEqual(ticket.status, "closed")


class AdminTests(TestCase):
    def setUp(self):
        self.root = User.objects.create_superuser("root", "root@x.co", "pw-Solide-123")
        self.client.force_login(self.root)

    def test_admin_lists_for_every_domain(self):
        names = ["accounts_user", "accounts_role", "catalog_product", "courses_course", "academy_certificate", "agents_aiagent",
                 "agents_aimodel", "automation_workflow", "automation_integration", "billing_order", "marketplace_order", "billing_payment",
                 "billing_subscription", "billing_invoice", "content_blogpost", "content_documentationpage", "support_supportticket",
                 "notifications_notification", "core_auditlog", "solutions_quoterequest"]
        for name in names:
            self.assertEqual(self.client.get(reverse(f"admin:{name}_changelist")).status_code, 200, name)

    def test_admin_changes_go_to_audit_log(self):
        from core.models import AuditLog

        self.client.post(reverse("admin:catalog_productcategory_add"), {"name": "Outils", "slug": "outils", "division": "software", "position": 0})
        self.assertTrue(AuditLog.objects.filter(action="admin.add", target_repr="Outils").exists())

    def test_audit_log_is_read_only(self):
        r = self.client.get(reverse("admin:core_auditlog_add"))
        self.assertEqual(r.status_code, 403)


class BackgroundTasksTests(TestCase):
    def test_every_scheduled_task_exists(self):
        from config.celery import app

        app.loader.import_default_modules()
        for name, entry in app.conf.beat_schedule.items():
            self.assertIn(entry["task"], app.tasks, name)

    def test_management_command_whitelist(self):
        from core.tasks import run_management_command

        with self.assertRaises(ValueError):
            run_management_command("flush")

    def test_notification_email_goes_through_task(self):
        from django.core import mail

        from notifications.services import notify

        user = User.objects.create_user("n", "n@x.co", "pw-Solide-123")
        notify(user, "Titre", "Corps", email=True)
        self.assertEqual(mail.outbox[-1].to, ["n@x.co"])

    def test_purge_old_logs(self):
        from core.tasks import purge_old_logs

        self.assertEqual(purge_old_logs(), 0)

    def test_stripe_sync_without_key_does_nothing(self):
        from billing.tasks import sync_subscriptions_from_stripe

        self.assertEqual(sync_subscriptions_from_stripe(), 0)


class PlatformSecurityTests(TestCase):
    def test_security_headers(self):
        r = self.client.get("/")
        self.assertTrue(r["X-Request-ID"])
        self.assertEqual(r["X-Frame-Options"], "DENY")
        self.assertEqual(r["Referrer-Policy"], "strict-origin-when-cross-origin")
        self.assertEqual(r["X-Content-Type-Options"], "nosniff") if r.has_header("X-Content-Type-Options") else None

    def test_staff_needs_2fa_for_admin(self):
        from django.test import override_settings

        staff = User.objects.create_user("equipe", "equipe@x.co", "pw-Solide-123", role="staff")
        self.client.force_login(staff)
        with override_settings(REQUIRE_STAFF_2FA=True):
            r = self.client.get("/admin/")
        self.assertRedirects(r, reverse("accounts:two_factor_setup"), fetch_redirect_response=False)

    def test_no_hardcoded_secrets_in_code(self):
        import re
        from pathlib import Path

        from django.conf import settings

        pattern = re.compile(r"(sk_live_[0-9a-zA-Z]{8,}|sk_test_[0-9a-zA-Z]{20,}|sk-ant-api[0-9a-zA-Z_-]{10,}|AKIA[0-9A-Z]{16}|"
                             r"-----BEGIN (RSA |EC )?PRIVATE KEY-----|whsec_[0-9a-zA-Z]{20,})")
        skip = {".venv", "node_modules", "tests", ".git", "staticfiles", "media"}
        found = []
        for path in Path(settings.BASE_DIR).rglob("*"):
            if path.suffix not in {".py", ".html", ".js", ".yml", ".yaml", ".json", ".md", ".example", ".toml"} or skip & set(path.parts):
                continue
            if pattern.search(path.read_text(encoding="utf-8", errors="ignore")):
                found.append(str(path))
        self.assertEqual(found, [])

    def test_uploads_are_validated(self):
        from django.core.exceptions import ValidationError
        from django.core.files.uploadedfile import SimpleUploadedFile

        from core.validators import validate_document_upload, validate_image_upload

        with self.assertRaises(ValidationError):
            validate_image_upload(SimpleUploadedFile("x.exe", b"MZ", content_type="image/png"))
        with self.assertRaises(ValidationError):
            validate_document_upload(SimpleUploadedFile("x.pdf", b"pas un pdf"))
        with self.assertRaises(ValidationError):
            validate_image_upload(SimpleUploadedFile("x.png", b"0" * (6 * 1024 * 1024)), max_mb=5)

    def test_audit_log_written(self):
        from core.models import AuditLog
        from core.services import audit

        user = User.objects.create_user("a", "a@x.co", "pw-Solide-123")
        audit("test.action", actor=user, target=user, password="secret", note="ok")
        entry = AuditLog.objects.get(action="test.action")
        self.assertEqual(entry.data["password"], "***")
        self.assertEqual(entry.data["note"], "ok")


class SeoPerformanceTests(TestCase):
    def test_sitemap_contains_platform_pages(self):
        Product.objects.create(name="Outil SEO", status="live")
        r = self.client.get("/sitemap.xml")
        for path in ("/ai/", "/software/", "/automation/", "/academy/", "/pricing/", "/solutions/", "/software/outil-seo/"):
            self.assertContains(r, path)

    def test_robots_hides_private_spaces(self):
        r = self.client.get("/robots.txt")
        for path in ("/dashboard/", "/client/", "/billing/", "/automation/hooks/"):
            self.assertContains(r, f"Disallow: {path}")
        self.assertContains(r, "Sitemap:")

    def test_open_graph_and_structured_data(self):
        r = self.client.get("/")
        self.assertContains(r, "og-image.png")
        self.assertContains(r, 'content="summary_large_image"')
        self.assertContains(r, '"@type": "Organization"')
        self.assertContains(r, 'rel="canonical"')

    def test_uploaded_image_is_resized(self):
        from io import BytesIO

        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image

        buffer = BytesIO()
        Image.new("RGB", (3000, 1500), "blue").save(buffer, "PNG")
        product = Product.objects.create(name="Logo géant", logo=SimpleUploadedFile("logo.png", buffer.getvalue(), content_type="image/png"))
        with Image.open(product.logo.path) as stored:
            self.assertLessEqual(max(stored.size), 512)

    def test_gzip_compression(self):
        r = self.client.get("/", HTTP_ACCEPT_ENCODING="gzip")
        self.assertEqual(r.get("Content-Encoding"), "gzip")


class ContentTests(TestCase):
    def setUp(self):
        from content.models import BlogPost, DocumentationPage

        self.post = BlogPost.objects.create(title="Automatiser ses factures", division="automation", excerpt="Guide",
                                            body="## Étape 1\n\nUn **texte** avec [lien](https://exemple.com) et `code`.\n\n"
                                                 "<script>alert(1)</script>\n\n[piège](javascript:alert(1))\n\n- un\n- deux\n\n```python\nprint('ok')\n```",
                                            status="published")
        self.draft = BlogPost.objects.create(title="Brouillon secret", body="x")
        self.doc = DocumentationPage.objects.create(title="Démarrer avec l'API", section="api", body="# Jeton\nTexte")

    def test_blog_lists_only_published(self):
        r = self.client.get(reverse("content:blog"))
        self.assertContains(r, "Automatiser ses factures")
        self.assertNotContains(r, "Brouillon secret")
        self.assertEqual(self.client.get(self.draft.get_absolute_url()).status_code, 404)
        self.assertContains(self.client.get(reverse("content:blog"), {"division": "ai"}), "Les premiers articles")

    def test_post_markdown_is_safe(self):
        r = self.client.get(self.post.get_absolute_url())
        self.assertContains(r, "<h2>Étape 1</h2>", html=False)
        self.assertContains(r, "<strong>texte</strong>")
        self.assertContains(r, '<a href="https://exemple.com" rel="noopener" target="_blank">lien</a>')
        self.assertNotContains(r, "<script>alert(1)</script>")
        self.assertNotContains(r, 'href="javascript:')
        self.assertContains(r, '<code class="language-python">')
        self.assertContains(r, '"@type": "BlogPosting"')

    def test_docs(self):
        self.assertContains(self.client.get(reverse("content:docs")), "Démarrer avec l")
        r = self.client.get(self.doc.get_absolute_url())
        self.assertContains(r, "<h2>Jeton</h2>", html=False)

    def test_blog_and_docs_in_sitemap_and_menu(self):
        r = self.client.get("/sitemap.xml")
        self.assertContains(r, "/blog/automatiser-ses-factures/")
        self.assertContains(r, "/docs/api/")
        home = self.client.get("/")
        self.assertContains(home, 'href="/blog/"')
        self.assertContains(home, 'href="/docs/"')


class SeedTests(TestCase):
    def test_seed_is_idempotent_and_pages_render(self):
        from io import StringIO

        from django.core.management import call_command

        from agents.models import AIAgent
        from billing.models import SubscriptionPlan
        from content.models import BlogPost
        from solutions.models import ServicePackage

        call_command("seed_plateforme", "--demo", stdout=StringIO())
        counts = (ServicePackage.objects.count(), SubscriptionPlan.objects.count(), AIAgent.objects.count(), BlogPost.objects.count())
        call_command("seed_plateforme", "--demo", stdout=StringIO())
        self.assertEqual(counts, (ServicePackage.objects.count(), SubscriptionPlan.objects.count(), AIAgent.objects.count(),
                                  BlogPost.objects.count()))
        self.assertGreaterEqual(counts[0], 10)
        for url in ("/", "/ai/", "/software/", "/software/youtube-uploader/", "/automation/", "/academy/", "/pricing/",
                    "/solutions/", "/blog/", "/docs/", "/en/pricing/"):
            self.assertEqual(self.client.get(url).status_code, 200, url)
        user = User.objects.create_user("demo", "demo@x.co", "pw-Solide-123")
        self.client.force_login(user)
        agent = AIAgent.objects.get(name="Conseiller Batch Code IA")
        r = self.client.post(reverse("agents:start", args=[agent.slug]), {"message": "Combien coûte un site vitrine ?"}, follow=True)
        self.assertContains(r, "Réponse de démonstration")


class ObservabilityTests(TestCase):
    def test_health_endpoints(self):
        for url in ("/health/", "/api/health/"):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200)
            self.assertEqual(r.json()["checks"]["database"], "ok")

    def test_health_reports_database_failure(self):
        from unittest import mock

        with mock.patch("core.metrics.connection.cursor", side_effect=Exception("panne")):
            r = self.client.get("/health/")
        self.assertEqual((r.status_code, r.json()["status"]), (503, "error"))

    def test_metrics_protected_by_token_or_staff(self):
        from django.test import override_settings

        self.client.get("/")
        self.assertEqual(self.client.get("/metrics/").status_code, 403)
        with override_settings(METRICS_TOKEN="jeton-de-test"):
            r = self.client.get("/metrics/", HTTP_AUTHORIZATION="Bearer jeton-de-test")
            self.assertEqual(self.client.get("/metrics/", HTTP_AUTHORIZATION="Bearer faux").status_code, 403)
        self.assertContains(r, "bci_requests_total")
        self.assertContains(r, "bci_revenue_target_dollars")
        staff = User.objects.create_user("equipe", "equipe@x.co", "pw-Solide-123", role="staff")
        self.client.force_login(staff)
        self.assertEqual(self.client.get("/metrics/").status_code, 200)

    def test_server_errors_are_emailed_to_admins(self):
        from django.conf import settings

        handlers = settings.LOGGING["loggers"]["django.request"]["handlers"]
        self.assertIn("mail_admins", handlers)


class JsonLdSafetyTests(TestCase):
    def test_script_tag_cannot_be_closed(self):
        import json

        product = Product.objects.create(name='</script><script>alert(1)</script>', status="live", tagline="a & b")
        r = self.client.get(product.get_absolute_url())
        html = r.content.decode()
        self.assertNotIn("<script>alert(1)</script>", html)
        block = html.split('<script type="application/ld+json">')[1].split("</script>")[0]
        self.assertEqual(json.loads(block)["name"], '</script><script>alert(1)</script>')

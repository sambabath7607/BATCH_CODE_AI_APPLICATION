"""Page administrateur « Cours et professeurs » et suivi de la présence en ligne."""
from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from courses.models import Course


class AdminOverviewTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user("admin", "admin@example.com", "pw-Solide-123", role="admin")
        self.online = User.objects.create_user("prof_on", "on@example.com", "pw-Solide-123", role="instructor",
                                               last_seen=timezone.now())
        self.offline = User.objects.create_user("prof_off", "off@example.com", "pw-Solide-123", role="instructor",
                                                last_seen=timezone.now() - timedelta(hours=3))
        Course.objects.create(instructor=self.online, title="Python publié", is_published=True)
        Course.objects.create(instructor=self.offline, title="Django brouillon")
        self.url = reverse("analytics:admin_overview")

    def test_admin_sees_all_courses_and_teachers_online_first(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.url)
        self.assertContains(resp, "Python publié")
        self.assertContains(resp, "Django brouillon")
        teachers = resp.context["teachers"]
        self.assertEqual([t.username for t in teachers], ["prof_on", "prof_off"])
        self.assertEqual(resp.context["online_count"], 1)
        self.assertContains(resp, "presence on", count=1)

    def test_status_filter(self):
        self.client.force_login(self.admin)
        resp = self.client.get(self.url, {"statut": "brouillons"})
        self.assertContains(resp, "Django brouillon")
        self.assertNotContains(resp, "Python publié")

    def test_reserved_to_admins(self):
        self.client.force_login(self.online)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 302)

    def test_visiting_the_site_marks_user_online(self):
        self.client.force_login(self.offline)
        self.client.get(reverse("courses:list"))
        self.offline.refresh_from_db()
        self.assertTrue(self.offline.is_online)

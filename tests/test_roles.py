"""Rôles et permissions : 8 rôles, rôles supplémentaires, groupes de permissions, décorateurs, profil, mot de passe."""
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.test import RequestFactory, TestCase
from django.urls import reverse

from accounts.models import Profile, Role, User
from accounts.permissions import role_required
from accounts.roles import SYSTEM_ROLES, add_role, has_role, remove_role, sync_system_roles, user_roles


class RoleModelTests(TestCase):
    def test_system_roles_exist_with_groups(self):
        sync_system_roles()
        self.assertEqual(set(Role.objects.values_list("slug", flat=True)) >= set(SYSTEM_ROLES), True)
        admin_role = Role.objects.get(slug="admin")
        self.assertTrue(admin_role.group.permissions.filter(codename="change_product").exists())
        staff_role = Role.objects.get(slug="staff")
        self.assertTrue(staff_role.group.permissions.filter(codename="view_payment").exists())
        self.assertFalse(staff_role.group.permissions.filter(codename="delete_payment").exists())

    def test_visitor_user_and_implied_roles(self):
        self.assertEqual(user_roles(AnonymousUser()), {"visitor"})
        student = User.objects.create_user("eleve", "eleve@x.co", "pw-Solide-123")
        self.assertEqual(user_roles(student), {"student", "user"})
        admin = User.objects.create_user("chef", "chef@x.co", "pw-Solide-123", role="admin")
        self.assertTrue(has_role(admin, "staff"))
        self.assertTrue(admin.is_staff)  # accès à l'administration
        root = User.objects.create_superuser("root", "root@x.co", "pw-Solide-123")
        self.assertTrue(has_role(root, "instructor", "customer"))

    def test_superadmin_requires_superuser(self):
        u = User.objects.create_user("faux", "faux@x.co", "pw-Solide-123", role="superadmin")
        self.assertEqual(u.role, "admin")

    def test_extra_roles_and_custom_role(self):
        u = User.objects.create_user("eleve", "eleve@x.co", "pw-Solide-123")
        self.assertTrue(add_role(u, "customer"))
        self.assertFalse(add_role(u, "customer"))
        self.assertTrue(has_role(u, "customer"))
        Role.objects.create(slug="partenaire", name="Partenaire")  # nouveau rôle sans code
        add_role(u, "partenaire")
        self.assertTrue(has_role(u, "partenaire"))
        remove_role(u, "customer")
        self.assertFalse(has_role(u, "customer"))

    def test_profile_created_automatically(self):
        u = User.objects.create_user("p", "p@x.co", "pw-Solide-123")
        self.assertTrue(Profile.objects.filter(user=u).exists())


class PermissionDecoratorTests(TestCase):
    def test_role_required(self):
        view = role_required("staff")(lambda request: HttpResponse("ok"))
        factory = RequestFactory()
        request = factory.get("/")
        request.user = User.objects.create_user("e", "e@x.co", "pw-Solide-123")
        with self.assertRaises(PermissionDenied):
            view(request)
        request.user = User.objects.create_user("s", "s@x.co", "pw-Solide-123", role="staff")
        self.assertEqual(view(request).content, b"ok")
        request.user = AnonymousUser()
        self.assertEqual(view(request).status_code, 302)


class AccountPagesTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("eleve", "eleve@x.co", "pw-Solide-123")
        self.client.force_login(self.user)

    def test_profile_details_saved(self):
        r = self.client.post(reverse("accounts:profile"), {"first_name": "Ada", "last_name": "L", "bio": "", "company": "Batch",
                                                            "country": "Canada"})
        self.assertRedirects(r, reverse("accounts:profile"))
        self.assertEqual(Profile.objects.get(user=self.user).company, "Batch")

    def test_avatar_must_be_an_image(self):
        from django.core.files.uploadedfile import SimpleUploadedFile

        fake = SimpleUploadedFile("photo.png", b"pas une image", content_type="image/png")
        r = self.client.post(reverse("accounts:profile"), {"first_name": "A", "avatar": fake})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "image valide")

    def test_password_change(self):
        r = self.client.post(reverse("password_change"), {"old_password": "pw-Solide-123", "new_password1": "Nouveau-Solide-2026",
                                                           "new_password2": "Nouveau-Solide-2026"})
        self.assertRedirects(r, reverse("password_change_done"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("Nouveau-Solide-2026"))
        self.assertContains(self.client.get(reverse("password_change_done")), "site-header")

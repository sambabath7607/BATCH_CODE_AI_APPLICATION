"""Image de couverture d'une formation : téléversement par le professeur et affichage dans les cartes."""
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from accounts.models import User
from courses.models import Course


def png(name="cover.png", size=(60, 34)):
    buf = BytesIO()
    Image.new("RGB", size, (45, 123, 255)).save(buf, "PNG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type="image/png")


class CourseCoverTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user("prof", "prof@example.com", "pw-Solide-123", role="instructor")
        self.client.force_login(self.teacher)

    def create(self, **extra):
        data = {"title": "Python pour débuter", "level": "beginner", "price": "0", "description": "x"}
        data.update(extra)
        return self.client.post(reverse("courses:course_create"), data)

    def test_teacher_uploads_cover_and_it_shows_in_catalogue_card(self):
        self.create(cover_image=png())
        course = Course.objects.get()
        self.assertTrue(course.cover_image.name.startswith("courses/covers/"))
        course.is_published = True
        course.save()
        self.client.logout()
        page = self.client.get(reverse("courses:list"))
        self.assertContains(page, "cover has-image")
        self.assertContains(page, course.cover_url.replace("&", "&amp;"))
        resp = self.client.get(course.cover_url)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp["Content-Type"], "image/png")

    def test_course_without_cover_keeps_gradient(self):
        self.create()
        course = Course.objects.get()
        self.assertEqual(course.cover_url, "")
        self.assertEqual(self.client.get(reverse("courses:cover", args=[course.slug])).status_code, 404)

    def test_draft_cover_is_private(self):
        self.create(cover_image=png())
        course = Course.objects.get()
        self.assertEqual(self.client.get(course.cover_url).status_code, 200)
        self.client.logout()
        self.assertEqual(self.client.get(course.cover_url).status_code, 404)

    def test_rejects_non_image_and_wrong_format(self):
        self.create(cover_image=SimpleUploadedFile("cover.png", b"pas une image", content_type="image/png"))
        self.create(cover_image=png("cover.gif"))
        self.assertFalse(Course.objects.exists())

    def test_replacing_cover_deletes_old_file(self):
        self.create(cover_image=png("a.png"))
        course = Course.objects.get()
        old = course.cover_image.name
        data = {"title": course.title, "level": "beginner", "price": "0", "description": "x", "cover_image": png("b.png")}
        self.client.post(reverse("courses:course_edit", args=[course.pk]), data)
        course.refresh_from_db()
        self.assertNotEqual(course.cover_image.name, old)
        self.assertFalse(course.cover_image.storage.exists(old))

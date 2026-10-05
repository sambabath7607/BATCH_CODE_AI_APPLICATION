import time

from django.test import TestCase
from rest_framework.test import APIClient

from accounts import security
from accounts.models import User
from api.models import ApiToken
from learning.models import Enrollment, Submission
from courses.models import Lesson

from .test_flow import make_course

PW = "pw-Solide-123"
SECRET = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"


class MobileApiTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user("prof", "p@x.co", PW, role="instructor")
        self.student = User.objects.create_user("eleve", "e@x.co", PW)
        self.course, self.intro, self.loops, self.quiz_lesson, self.quiz = make_course(self.teacher)
        self.enr = Enrollment.objects.create(user=self.student, course=self.course)
        self.api = APIClient()

    def login(self, **extra):
        return self.api.post("/api/auth/login/", {"username": "eleve", "password": PW, **extra}, format="json")

    def auth(self):
        token = self.login().json()["token"]
        self.api.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        return token

    def test_login_returns_token_stored_hashed(self):
        r = self.login()
        self.assertEqual(r.status_code, 200)
        token = r.json()["token"]
        self.assertFalse(ApiToken.objects.filter(key_hash=token).exists())
        self.assertTrue(ApiToken.objects.filter(key_hash=ApiToken.hash(token)).exists())

    def test_bad_password_and_lockout(self):
        for _ in range(5):
            self.api.post("/api/auth/login/", {"username": "eleve", "password": "x"}, format="json")
        self.assertEqual(self.login().status_code, 429)

    def test_token_gives_access_and_logout_revokes(self):
        token = self.auth()
        self.assertEqual(self.api.get("/api/me/enrollments/").json()["count"], 1)
        self.assertEqual(self.api.get("/api/me/").json()["username"], "eleve")
        self.api.post("/api/auth/logout/")
        self.api.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        self.assertEqual(self.api.get("/api/me/enrollments/").status_code, 401)

    def test_invalid_token_rejected(self):
        self.api.credentials(HTTP_AUTHORIZATION="Bearer nope")
        self.assertEqual(self.api.get("/api/me/").status_code, 401)

    def test_two_factor_required_over_api(self):
        self.student.totp_secret, self.student.totp_enabled = SECRET, True
        self.student.save()
        r = self.login()
        self.assertEqual(r.status_code, 401)
        self.assertTrue(r.json()["two_factor_required"])
        self.assertEqual(self.login(code="000000").status_code, 401)
        code = security._hotp(SECRET, int(time.time() // 30))
        self.assertEqual(self.login(code=code).status_code, 200)

    def test_inactive_user_token_rejected(self):
        self.auth()
        self.student.is_active = False
        self.student.save()
        self.assertEqual(self.api.get("/api/me/").status_code, 401)

    def test_enrollment_detail_has_outline_and_progress(self):
        self.auth()
        r = self.api.get(f"/api/me/enrollments/{self.enr.pk}/").json()
        self.assertEqual(len(r["modules"][0]["lessons"]), 3)
        self.assertEqual(r["done_lesson_ids"], [])
        self.api.post(f"/api/lessons/{self.intro.pk}/complete/")
        r = self.api.get(f"/api/me/enrollments/{self.enr.pk}/").json()
        self.assertEqual(r["done_lesson_ids"], [self.intro.pk])

    def test_cannot_read_other_users_enrollment(self):
        other = User.objects.create_user("autre", "a@x.co", PW)
        e2 = Enrollment.objects.create(user=other, course=self.course)
        self.auth()
        self.assertEqual(self.api.get(f"/api/me/enrollments/{e2.pk}/").status_code, 404)

    def test_assignment_over_api(self):
        hw = Lesson.objects.create(module=self.intro.module, title="Devoir", kind="devoir", content="Faites-le", order=9)
        self.auth()
        r = self.api.post(f"/api/lessons/{hw.pk}/assignment/", {"text": "ma réponse"}, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Submission.objects.count(), 1)
        self.assertEqual(self.api.post(f"/api/lessons/{hw.pk}/assignment/", {"text": " "}, format="json").status_code, 400)
        self.assertEqual(self.api.get(f"/api/lessons/{hw.pk}/").json()["submission"]["text"], "ma réponse")

    def test_assignment_requires_enrollment(self):
        hw = Lesson.objects.create(module=self.intro.module, title="Devoir", kind="devoir", content="x", order=9)
        User.objects.create_user("autre", "a@x.co", PW)
        r = self.api.post("/api/auth/login/", {"username": "autre", "password": PW}, format="json")
        self.api.credentials(HTTP_AUTHORIZATION=f"Bearer {r.json()['token']}")
        self.assertEqual(self.api.post(f"/api/lessons/{hw.pk}/assignment/", {"text": "x"}, format="json").status_code, 404)

    def test_api_publish_respects_review_setting(self):
        from django.test import override_settings
        course = make_course(self.teacher, published=False)[0]
        r = self.api.post("/api/auth/login/", {"username": "prof", "password": PW}, format="json")
        self.api.credentials(HTTP_AUTHORIZATION=f"Bearer {r.json()['token']}")
        with override_settings(COURSE_REVIEW_REQUIRED=True):
            out = self.api.post(f"/api/instructor/courses/{course.pk}/publish/").json()
        course.refresh_from_db()
        self.assertEqual(out["state"], "pending")
        self.assertFalse(course.is_published)

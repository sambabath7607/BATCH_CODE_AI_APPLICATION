from decimal import Decimal

from django.contrib import admin as dj_admin
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from courses.admin import CourseTeacherAdmin
from courses.models import Course, CourseTeacher, Lesson, Module, course_teachers
from learning.models import Enrollment, Submission
from marketplace.models import Order, OrderItemShare
from marketplace.services import TeacherRequired, create_order, fulfill_order, resolve_teacher
from notifications.models import Notification

PW = "pw-Solide-123"


class Base(TestCase):
    def setUp(self):
        self.lead = User.objects.create_user("lead", "l@x.co", PW, role="instructor")
        self.t2 = User.objects.create_user("deux", "d@x.co", PW, role="instructor")
        self.t3 = User.objects.create_user("trois", "t@x.co", PW, role="instructor")
        self.admin = User.objects.create_user("adm", "a@x.co", PW, role="admin")
        self.student = User.objects.create_user("eleve", "e@x.co", PW, email_verified=True)
        self.course = Course.objects.create(instructor=self.lead, title="Django", price="100.00", is_published=True)
        module = Module.objects.create(course=self.course, title="M1", order=1)
        Lesson.objects.create(module=module, title="L1", kind="text", content="x", order=1)
        CourseTeacher.objects.create(course=self.course, teacher=self.t2, status="accepted")


class ChoiceTests(Base):
    def test_available_teachers(self):
        self.assertEqual([u.username for u in course_teachers(self.course)], ["lead", "deux"])

    def test_pending_or_rejected_not_available(self):
        CourseTeacher.objects.create(course=self.course, teacher=self.t3, status="pending")
        self.assertNotIn(self.t3, course_teachers(self.course))

    def test_choice_required_when_several(self):
        with self.assertRaises(TeacherRequired):
            create_order(self.student, [self.course])
        with self.assertRaises(TeacherRequired):
            create_order(self.student, [self.course], teachers={self.course.pk: self.t3.pk})

    def test_single_teacher_chosen_automatically(self):
        CourseTeacher.objects.filter(teacher=self.t2).delete()
        self.assertEqual(resolve_teacher(self.course), self.lead)

    def test_chosen_teacher_gets_80_percent_platform_20(self):
        order = create_order(self.student, [self.course], teachers={self.course.pk: self.t2.pk})
        item = order.items.get()
        share = item.shares.get()
        self.assertEqual((share.teacher, share.amount), (self.t2, Decimal("80.00")))
        self.assertEqual((item.platform_fee, item.instructor_earning), (Decimal("20.00"), Decimal("80.00")))
        self.assertFalse(OrderItemShare.objects.filter(teacher=self.lead).exists())

    def test_enrollment_remembers_teacher_and_only_they_get_notified(self):
        fulfill_order(create_order(self.student, [self.course], teachers={self.course.pk: self.t2.pk}))
        self.assertEqual(Enrollment.objects.get().teacher, self.t2)
        self.assertTrue(Notification.objects.filter(user=self.t2, title__contains="vente").exists())
        self.assertFalse(Notification.objects.filter(user=self.lead, title__contains="vente").exists())

    def test_buy_view_requires_choice_and_accepts_it(self):
        self.client.login(username="eleve", password=PW)
        self.client.post(reverse("marketplace:buy", args=[self.course.pk]))
        self.assertEqual(Order.objects.count(), 0)
        from types import SimpleNamespace
        from unittest import mock
        with mock.patch("marketplace.services.stripe.checkout.Session.create", return_value=SimpleNamespace(id="cs_1", url="https://s.test")), \
                self.settings(STRIPE_SECRET_KEY="sk_test_x"):
            self.client.post(reverse("marketplace:buy", args=[self.course.pk]), {"teacher": self.t2.pk})
        self.assertEqual(Order.objects.get().items.get().teacher, self.t2)

    def test_course_page_shows_picker_with_all_teachers(self):
        self.client.login(username="eleve", password=PW)
        r = self.client.get(self.course.get_absolute_url())
        self.assertContains(r, "Choisissez votre professeur")
        self.assertContains(r, 'value="%d"' % self.t2.pk)

    def test_free_course_needs_no_teacher(self):
        free = Course.objects.create(instructor=self.admin, title="Gratuit", price="0", is_published=True)
        Module.objects.create(course=free, title="M", order=1)
        order = create_order(self.student, [free])
        fulfill_order(order)
        self.assertEqual(Enrollment.objects.get(course=free).teacher, None)

    def test_paid_course_without_any_teacher_cannot_be_bought(self):
        orphan = Course.objects.create(instructor=self.admin, title="Orphelin", price="50", is_published=True)
        with self.assertRaises(TeacherRequired):
            create_order(self.student, [orphan])

    def test_api_course_detail_lists_teachers_and_checkout_validates(self):
        from rest_framework.test import APIClient
        api = APIClient()
        data = api.get(f"/api/courses/{self.course.slug}/").json()
        self.assertEqual({t["name"] for t in data["teachers"]}, {"lead", "deux"})
        api.force_authenticate(self.student)
        r = api.post("/api/checkout/", {"course_ids": [self.course.pk]}, format="json")
        self.assertEqual(r.status_code, 400)


class RevenueTests(Base):
    def test_teacher_revenue_only_for_their_students(self):
        fulfill_order(create_order(self.student, [self.course], teachers={self.course.pk: self.t2.pk}))
        self.client.login(username="deux", password=PW)
        self.assertEqual(self.client.get(reverse("courses:instructor_earnings")).context["totals"]["net"], Decimal("80.00"))
        self.client.login(username="lead", password=PW)
        self.assertEqual(self.client.get(reverse("courses:instructor_earnings")).context["totals"]["net"], Decimal("0.00"))

    def test_refund_removes_revenue(self):
        order = create_order(self.student, [self.course], teachers={self.course.pk: self.t2.pk})
        fulfill_order(order)
        Order.objects.update(status="refunded")
        self.client.login(username="deux", password=PW)
        self.assertEqual(self.client.get(reverse("courses:instructor_earnings")).context["totals"]["net"], Decimal("0.00"))


class ApplicationTests(Base):
    def test_teacher_applies_and_admin_accepts(self):
        self.client.login(username="trois", password=PW)
        self.assertContains(self.client.get(self.course.get_absolute_url()), "Postuler pour enseigner")
        self.client.post(reverse("courses:apply_to_teach", args=[self.course.pk]), {"message": "Je connais le sujet"})
        link = CourseTeacher.objects.get(teacher=self.t3)
        self.assertEqual(link.status, "pending")
        self.assertTrue(Notification.objects.filter(user=self.admin, title__contains="Candidature").exists())
        self.assertEqual(self.client.get(reverse("courses:teach_course", args=[self.course.pk])).status_code, 403)
        CourseTeacherAdmin(CourseTeacher, dj_admin.site).accept(None, CourseTeacher.objects.filter(pk=link.pk))
        self.assertEqual(self.client.get(reverse("courses:teach_course", args=[self.course.pk])).status_code, 200)
        self.assertIn(self.t3, course_teachers(self.course))

    def test_student_cannot_apply_and_duplicate_ignored(self):
        self.client.login(username="eleve", password=PW)
        self.client.post(reverse("courses:apply_to_teach", args=[self.course.pk]))
        self.assertEqual(CourseTeacher.objects.filter(teacher=self.student).count(), 0)
        self.client.login(username="trois", password=PW)
        for _ in range(2):
            self.client.post(reverse("courses:apply_to_teach", args=[self.course.pk]))
        self.assertEqual(CourseTeacher.objects.filter(teacher=self.t3).count(), 1)


class PermissionTests(Base):
    def test_accepted_teacher_cannot_edit_program_or_publish(self):
        lesson = Lesson.objects.get()
        self.client.login(username="deux", password=PW)
        self.assertEqual(self.client.get(reverse("courses:lesson_edit", args=[lesson.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse("courses:lesson_create", args=[self.course.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse("courses:course_publish", args=[self.course.pk])).status_code, 403)

    def test_teacher_sees_and_grades_only_own_students(self):
        other = User.objects.create_user("autre", "o@x.co", PW)
        hw = Lesson.objects.create(module=Module.objects.get(), title="D", kind="devoir", content="x", order=5)
        mine = Enrollment.objects.create(user=self.student, course=self.course, teacher=self.t2)
        theirs = Enrollment.objects.create(user=other, course=self.course, teacher=self.lead)
        s1 = Submission.objects.create(enrollment=mine, lesson=hw, text="a")
        s2 = Submission.objects.create(enrollment=theirs, lesson=hw, text="b")
        self.client.login(username="deux", password=PW)
        r = self.client.get(reverse("courses:course_students", args=[self.course.pk]))
        self.assertContains(r, "eleve")
        self.assertNotContains(r, "autre")
        self.assertEqual(self.client.post(reverse("courses:assignment_grade", args=[s1.pk]), {"score": "90"}).status_code, 302)
        self.assertEqual(self.client.post(reverse("courses:assignment_grade", args=[s2.pk]), {"score": "90"}).status_code, 403)

    def test_lead_sees_everyone(self):
        other = User.objects.create_user("autre", "o@x.co", PW)
        Enrollment.objects.create(user=self.student, course=self.course, teacher=self.t2)
        Enrollment.objects.create(user=other, course=self.course, teacher=self.lead)
        self.client.login(username="lead", password=PW)
        r = self.client.get(reverse("courses:course_students", args=[self.course.pk]))
        self.assertContains(r, "eleve")
        self.assertContains(r, "autre")

    def test_assignment_notifies_students_teacher(self):
        from learning.services import submit_assignment
        hw = Lesson.objects.create(module=Module.objects.get(), title="D", kind="devoir", content="x", order=5)
        enr = Enrollment.objects.create(user=self.student, course=self.course, teacher=self.t2)
        submit_assignment(enr, hw, "ma réponse")
        self.assertTrue(Notification.objects.filter(user=self.t2, title__contains="devoir").exists())

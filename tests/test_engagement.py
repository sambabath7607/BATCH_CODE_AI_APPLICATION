from datetime import timedelta
from unittest import mock

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from courses.models import Course, Lesson
from learning.badges import _streaks, award_badges, points, user_stats
from learning.models import Discussion, Enrollment, LessonProgress, Submission, UserBadge
from learning.services import submit_assignment
from notifications.models import Notification

from .test_flow import make_course


class Base(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user("prof", "p@x.co", "pw-Solide-123", role="instructor")
        self.student = User.objects.create_user("eleve", "e@x.co", "pw-Solide-123")
        self.stranger = User.objects.create_user("autre", "a@x.co", "pw-Solide-123")
        self.course, self.intro, self.loops, *_ = make_course(self.teacher)
        self.enr = Enrollment.objects.create(user=self.student, course=self.course)
        self.client.login(username="eleve", password="pw-Solide-123")


class AssignmentTests(Base):
    def setUp(self):
        super().setUp()
        self.hw = Lesson.objects.create(module=self.intro.module, title="Devoir 1", kind="devoir", content="Écrivez une boucle.", order=9)

    def test_submit_completes_lesson_and_notifies_teacher(self):
        r = self.client.post(reverse("learning:assignment_submit", args=[self.course.slug, self.hw.pk]), {"text": "for i in range(3): pass"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Submission.objects.count(), 1)
        self.assertTrue(LessonProgress.objects.get(enrollment=self.enr, lesson=self.hw).completed)
        self.assertTrue(Notification.objects.filter(user=self.teacher, title__contains="devoir").exists())

    def test_cannot_complete_assignment_without_submitting(self):
        self.client.post(reverse("learning:lesson_complete", args=[self.course.slug, self.hw.pk]))
        self.assertFalse(LessonProgress.objects.filter(enrollment=self.enr, lesson=self.hw, completed=True).exists())

    def test_empty_submission_rejected(self):
        self.client.post(reverse("learning:assignment_submit", args=[self.course.slug, self.hw.pk]), {"text": "  "})
        self.assertEqual(Submission.objects.count(), 0)

    def test_non_enrolled_cannot_submit(self):
        self.client.login(username="autre", password="pw-Solide-123")
        r = self.client.post(reverse("learning:assignment_submit", args=[self.course.slug, self.hw.pk]), {"text": "x"})
        self.assertEqual(r.status_code, 404)

    def test_teacher_grades_student_notified_and_locked(self):
        sub = submit_assignment(self.enr, self.hw, "ma réponse")
        self.client.login(username="prof", password="pw-Solide-123")
        self.assertContains(self.client.get(reverse("courses:course_assignments", args=[self.course.pk])), "eleve")
        r = self.client.post(reverse("courses:assignment_grade", args=[sub.pk]), {"score": "85", "feedback": "Bien"})
        self.assertEqual(r.status_code, 302)
        sub.refresh_from_db()
        self.assertEqual((sub.score, sub.is_graded), (85, True))
        self.assertTrue(Notification.objects.filter(user=self.student, title__contains="corrigé").exists())
        with self.assertRaises(ValueError):
            submit_assignment(self.enr, self.hw, "modif")

    def test_invalid_score_rejected_and_other_teacher_blocked(self):
        sub = submit_assignment(self.enr, self.hw, "x")
        self.client.login(username="prof", password="pw-Solide-123")
        self.client.post(reverse("courses:assignment_grade", args=[sub.pk]), {"score": "150"})
        sub.refresh_from_db()
        self.assertFalse(sub.is_graded)
        User.objects.create_user("prof2", "p2@x.co", "pw-Solide-123", role="instructor")
        self.client.login(username="prof2", password="pw-Solide-123")
        self.assertEqual(self.client.get(reverse("courses:assignment_grade", args=[sub.pk])).status_code, 403)

    def test_student_sees_grade_on_lesson_page(self):
        sub = submit_assignment(self.enr, self.hw, "x")
        sub.score, sub.feedback, sub.graded_at = 70, "Correct", timezone.now()
        sub.save()
        r = self.client.get(self.hw.get_absolute_url())
        self.assertContains(r, "70 / 100")
        self.assertContains(r, "Correct")


class DiscussionTests(Base):
    def test_ask_and_reply_flow_with_notifications(self):
        r = self.client.post(reverse("learning:discussions", args=[self.course.slug]), {"title": "Aide", "body": "Je bloque", "lesson": self.loops.pk})
        d = Discussion.objects.get()
        self.assertRedirects(r, reverse("learning:discussion", args=[self.course.slug, d.pk]))
        self.assertTrue(Notification.objects.filter(user=self.teacher, title__contains="question").exists())
        self.client.login(username="prof", password="pw-Solide-123")
        self.client.post(reverse("learning:discussion", args=[self.course.slug, d.pk]), {"body": "Regarde la leçon 2"})
        self.assertEqual(d.replies.count(), 1)
        self.assertTrue(Notification.objects.filter(user=self.student, title__contains="Réponse").exists())

    def test_outsider_blocked(self):
        self.client.login(username="autre", password="pw-Solide-123")
        r = self.client.get(reverse("learning:discussions", args=[self.course.slug]))
        self.assertEqual(r.status_code, 302)
        self.client.post(reverse("learning:discussions", args=[self.course.slug]), {"title": "x", "body": "y"})
        self.assertEqual(Discussion.objects.count(), 0)

    def test_html_is_escaped(self):
        self.client.post(reverse("learning:discussions", args=[self.course.slug]), {"title": "<b>t</b>", "body": "<script>alert(1)</script>"})
        d = Discussion.objects.get()
        r = self.client.get(reverse("learning:discussion", args=[self.course.slug, d.pk]))
        self.assertNotContains(r, "<script>alert(1)</script>")


class GamificationTests(Base):
    def test_streak_logic(self):
        today = timezone.localdate()
        days = {today, today - timedelta(days=1), today - timedelta(days=2), today - timedelta(days=10)}
        self.assertEqual(_streaks(days), (3, 3))
        self.assertEqual(_streaks({today - timedelta(days=5)}), (0, 1))
        self.assertEqual(_streaks(set()), (0, 0))

    def test_badges_and_points_awarded_once(self):
        self.client.post(reverse("learning:lesson_complete", args=[self.course.slug, self.intro.pk]))
        self.assertTrue(UserBadge.objects.filter(user=self.student, code="first_lesson").exists())
        self.assertEqual(award_badges(self.student), [])
        self.assertEqual(points(user_stats(self.student)), 10)

    def test_leaderboard_is_opt_in(self):
        self.client.post(reverse("learning:lesson_complete", args=[self.course.slug, self.intro.pk]))
        self.assertNotContains(self.client.get(reverse("learning:leaderboard")), "<td>eleve</td>")
        self.student.show_on_leaderboard = True
        self.student.save()
        self.assertContains(self.client.get(reverse("learning:leaderboard")), "<td>eleve</td>")

    def test_dashboard_shows_badges(self):
        self.assertContains(self.client.get(reverse("accounts:dashboard")), "Mes badges")


class CertificatePdfTests(Base):
    def test_pdf_requires_completion_then_downloads(self):
        url = reverse("learning:certificate_pdf", args=[self.course.slug])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.enr.issue_certificate()
        r = self.client.get(url)
        self.assertEqual(r["Content-Type"], "application/pdf")
        self.assertTrue(r.content.startswith(b"%PDF"))

    def test_other_user_cannot_get_pdf(self):
        self.enr.issue_certificate()
        self.client.login(username="autre", password="pw-Solide-123")
        self.assertEqual(self.client.get(reverse("learning:certificate_pdf", args=[self.course.slug])).status_code, 404)


class InstructorProfileTests(Base):
    def test_public_profile(self):
        r = self.client.get(reverse("instructor_profile", args=["prof"]))
        self.assertContains(r, "Python pour débutants")

    def test_student_or_empty_teacher_is_404(self):
        self.assertEqual(self.client.get(reverse("instructor_profile", args=["eleve"])).status_code, 404)
        User.objects.create_user("vide", "v@x.co", "pw-Solide-123", role="instructor")
        self.assertEqual(self.client.get(reverse("instructor_profile", args=["vide"])).status_code, 404)

    def test_draft_only_teacher_hidden(self):
        t = User.objects.create_user("brouillon", "b@x.co", "pw-Solide-123", role="instructor")
        make_course(t, published=False)
        self.assertEqual(self.client.get(reverse("instructor_profile", args=["brouillon"])).status_code, 404)


class ReviewWorkflowTests(TestCase):
    def setUp(self):
        self.teacher = User.objects.create_user("prof", "p@x.co", "pw-Solide-123", role="instructor")
        self.admin = User.objects.create_user("adm", "ad@x.co", "pw-Solide-123", role="admin")
        self.course = make_course(self.teacher, published=False)[0]
        self.client.login(username="prof", password="pw-Solide-123")
        self.url = reverse("courses:course_publish", args=[self.course.pk])

    def test_default_publishes_directly(self):
        self.client.post(self.url)
        self.course.refresh_from_db()
        self.assertTrue(self.course.is_published)
        self.assertEqual(self.course.review_status, "approved")

    @override_settings(COURSE_REVIEW_REQUIRED=True)
    def test_review_required_goes_pending_then_admin_approves(self):
        self.client.post(self.url)
        self.course.refresh_from_db()
        self.assertFalse(self.course.is_published)
        self.assertEqual(self.course.review_status, "pending")
        self.assertTrue(Notification.objects.filter(user=self.admin, title__contains="valider").exists())
        from courses.admin import CourseAdmin
        from django.contrib import admin as dj_admin
        CourseAdmin(Course, dj_admin.site).approve(mock.Mock(), Course.objects.filter(pk=self.course.pk))
        self.course.refresh_from_db()
        self.assertTrue(self.course.is_published)
        self.assertTrue(Notification.objects.filter(user=self.teacher, title__contains="validé").exists())

    @override_settings(COURSE_REVIEW_REQUIRED=True)
    def test_rejected_course_stays_hidden(self):
        from courses.admin import CourseAdmin
        from django.contrib import admin as dj_admin
        CourseAdmin(Course, dj_admin.site).reject(mock.Mock(), Course.objects.filter(pk=self.course.pk))
        self.course.refresh_from_db()
        self.assertFalse(self.course.is_published)
        self.assertEqual(self.course.review_status, "rejected")


class AssignmentCertificateTests(Base):
    """Le certificat exige que tous les devoirs obligatoires soient corrigés et réussis."""

    def setUp(self):
        super().setUp()
        from learning.services import _complete
        self.hw = Lesson.objects.create(module=self.intro.module, title="Devoir final", kind="devoir", content="Écrivez une boucle.", order=9)
        for lesson in Lesson.objects.filter(module=self.intro.module).exclude(pk=self.hw.pk):
            _complete(self.enr, lesson)
        self.enr.refresh_from_db()

    def grade(self, sub, score):
        self.client.login(username="prof", password="pw-Solide-123")
        self.client.post(reverse("courses:assignment_grade", args=[sub.pk]), {"score": str(score)})
        self.client.login(username="eleve", password="pw-Solide-123")
        self.enr.refresh_from_db()

    def test_no_certificate_while_assignment_not_graded(self):
        submit_assignment(self.enr, self.hw, "ma réponse")
        self.enr.refresh_from_db()
        self.assertFalse(self.enr.is_completed)
        self.assertContains(self.client.get(reverse("learning:course_home", args=[self.course.slug])), "Toutes vos leçons sont terminées")
        r = self.client.get(reverse("learning:certificate", args=[self.course.slug]), follow=True)
        self.assertContains(r, "corrigés et réussis")

    @override_settings(ASSIGNMENT_PASS_MARK=50)
    def test_failed_assignment_blocks_certificate_and_can_be_resubmitted(self):
        sub = submit_assignment(self.enr, self.hw, "première version")
        self.grade(sub, 40)
        self.assertFalse(self.enr.is_completed)
        self.assertContains(self.client.get(self.hw.get_absolute_url()), "Renvoyer mon devoir")
        Notification.objects.filter(user=self.teacher).delete()
        submit_assignment(self.enr, self.hw, "version corrigée")
        sub.refresh_from_db()
        self.assertEqual((sub.text, sub.score, sub.is_graded), ("version corrigée", None, False))
        self.assertTrue(Notification.objects.filter(user=self.teacher, title__contains="devoir").exists())
        self.grade(sub, 80)
        self.assertTrue(self.enr.is_completed)
        self.assertTrue(self.enr.certificate_code)

    def test_grading_last_assignment_issues_certificate(self):
        sub = submit_assignment(self.enr, self.hw, "ma réponse")
        self.grade(sub, 90)
        self.assertTrue(self.enr.is_completed)
        self.assertTrue(Notification.objects.filter(user=self.student, title__contains="Cours terminé").exists())
        with self.assertRaises(ValueError):
            submit_assignment(self.enr, self.hw, "modif après réussite")

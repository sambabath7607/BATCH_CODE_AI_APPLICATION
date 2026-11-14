"""Position des formations : numéro choisi par l'administrateur, échange automatique, ordre du catalogue et de l'accueil."""
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from courses.models import Course


class PositionTests(TestCase):
    def setUp(self):
        self.prof = User.objects.create_user("prof", "p@x.co", "pw-Solide-123", role="instructor")
        self.cours = [Course.objects.create(instructor=self.prof, title=f"Formation {n}", price=0, is_published=True)
                      for n in range(1, 6)]

    def positions(self):
        return {c.title: c.position for c in Course.objects.all()}

    def test_new_courses_go_to_the_end(self):
        self.assertEqual([c.position for c in self.cours], [1, 2, 3, 4, 5])
        nouveau = Course.objects.create(instructor=self.prof, title="Nouvelle", price=0)
        self.assertEqual(nouveau.position, 6)

    def test_changing_a_number_swaps_with_the_course_that_had_it(self):
        cinquieme = self.cours[4]
        cinquieme.position = 1
        cinquieme.save()
        self.assertEqual(self.positions(), {"Formation 1": 5, "Formation 2": 2, "Formation 3": 3, "Formation 4": 4,
                                            "Formation 5": 1})

    def test_free_number_is_simply_taken(self):
        premier = self.cours[0]
        premier.position = 10
        premier.save()
        self.assertEqual(self.positions()["Formation 1"], 10)
        self.assertEqual(sorted(self.positions().values()), [2, 3, 4, 5, 10])

    def test_admin_list_swaps_positions(self):
        admin = User.objects.create_superuser("admin", "a@x.co", "pw-Solide-123")
        self.client.force_login(admin)
        url = reverse("admin:courses_course_changelist")
        page = self.client.get(url)
        self.assertEqual(page.status_code, 200)
        formset = page.context["cl"].formset
        donnees = {"form-TOTAL_FORMS": str(formset.total_form_count()), "form-INITIAL_FORMS": str(formset.initial_form_count()),
                   "form-MIN_NUM_FORMS": "0", "form-MAX_NUM_FORMS": "1000", "_save": "Enregistrer"}
        for i, form in enumerate(formset.forms):
            donnees[f"form-{i}-id"] = str(form.instance.pk)
            # on donne le n° 2 à la formation 4 ; les autres numéros ne changent pas dans le formulaire
            donnees[f"form-{i}-position"] = "2" if form.instance.title == "Formation 4" else str(form.instance.position)
        self.client.post(url, donnees)
        self.assertEqual(self.positions()["Formation 4"], 2)
        self.assertEqual(self.positions()["Formation 2"], 4)

    def test_catalog_and_home_follow_positions(self):
        derniere = self.cours[4]
        derniere.position = 1
        derniere.save()
        catalogue = self.client.get(reverse("courses:list"))
        self.assertEqual([c.title for c in catalogue.context["page"].object_list],
                         ["Formation 5", "Formation 2", "Formation 3"])
        self.assertEqual([c.title for c in self.client.get("/").context["courses"]],
                         ["Formation 5", "Formation 2", "Formation 3"])
        # le visiteur peut toujours choisir un autre tri
        recents = self.client.get(reverse("courses:list") + "?tri=recent")
        self.assertEqual(recents.context["page"].object_list[0].title, "Formation 5")
        self.assertEqual(recents.context["page"].object_list[1].title, "Formation 4")

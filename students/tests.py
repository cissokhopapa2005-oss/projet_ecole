from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse

from .models import Student


def create_role_group(name, student_permissions):
    group, _ = Group.objects.get_or_create(name=name)
    student_type = ContentType.objects.get_for_model(Student)
    teacher_type = ContentType.objects.get(
        app_label="teachers",
        model="teacher",
    )
    permissions = list(
        Permission.objects.filter(
            content_type=student_type,
            codename__in=student_permissions,
        )
    )
    permissions.append(
        Permission.objects.get(
            content_type=teacher_type,
            codename="view_teacher",
        )
    )
    group.permissions.set(permissions)
    return group


class StudentCrudTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="enseignant")
        user.groups.add(
            create_role_group(
                "DIRECTION",
                {
                    "view_student",
                    "add_student",
                    "change_student",
                    "delete_student",
                },
            )
        )
        self.client.force_login(user)
        self.student = Student.objects.create(
            first_name="Awa",
            last_name="Diop",
            email="awa.diop@ecole.sn",
            phone="771234567",
            classe="L1",
        )

    def test_create_student_with_valid_data(self):
        response = self.client.post(
            reverse("students:create"),
            {
                "first_name": "Moussa",
                "last_name": "Ndiaye",
                "email": "moussa.ndiaye@ecole.sn",
                "phone": "77 123 45 68",
                "classe": "L1",
                "active": "on",
            },
        )

        student = Student.objects.get(email="moussa.ndiaye@ecole.sn")
        self.assertRedirects(
            response,
            reverse("students:detail", args=[student.id]),
        )
        self.assertEqual(Student.objects.count(), 2)

    def test_phone_validation_rejects_invalid_number(self):
        response = self.client.post(
            reverse("students:create"),
            {
                "first_name": "Moussa",
                "last_name": "Ndiaye",
                "email": "moussa.ndiaye@ecole.sn",
                "phone": "77-12",
                "classe": "L1",
                "active": "on",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Le numéro doit contenir 9 chiffres")
        self.assertFalse(Student.objects.filter(email="moussa.ndiaye@ecole.sn").exists())

    def test_duplicate_email_is_rejected_without_inserting_student(self):
        response = self.client.post(
            reverse("students:create"),
            {
                "first_name": "Moussa",
                "last_name": "Ndiaye",
                "email": self.student.email,
                "phone": "771234568",
                "classe": "L1",
                "active": "on",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("email", response.context["form"].errors)
        self.assertEqual(Student.objects.count(), 1)

    def test_search_and_class_filter_remain_available(self):
        Student.objects.create(
            first_name="Moussa",
            last_name="Fall",
            email="moussa.fall@ecole.sn",
            classe="L2",
        )

        search_response = self.client.get(
            reverse("students:list"),
            {"q": "Awa"},
        )
        self.assertContains(search_response, "Awa")
        self.assertNotContains(search_response, "Moussa")

        class_response = self.client.get(
            reverse("students:by_class", args=["L1"])
        )
        self.assertContains(class_response, "Awa")
        self.assertNotContains(class_response, "Moussa")

    def test_update_keeps_same_student(self):
        response = self.client.post(
            reverse("students:update", args=[self.student.id]),
            {
                "first_name": "Awa",
                "last_name": "Diop",
                "email": "awa.diop@ecole.sn",
                "phone": "77 123 45 67",
                "classe": "L2",
                "active": "on",
            },
        )
        self.assertRedirects(response, reverse("students:detail", args=[self.student.id]))
        self.student.refresh_from_db()
        self.assertEqual(self.student.classe, "L2")
        self.assertEqual(self.student.phone, "771234567")
        self.assertEqual(Student.objects.count(), 1)

    def test_delete_requires_post(self):
        response = self.client.get(reverse("students:delete", args=[self.student.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Student.objects.filter(id=self.student.id).exists())

        response = self.client.post(reverse("students:delete", args=[self.student.id]))
        self.assertRedirects(response, reverse("students:list"))
        self.assertFalse(Student.objects.filter(id=self.student.id).exists())


class LoginRequiredViewTests(TestCase):
    def setUp(self):
        self.student = Student.objects.create(
            first_name="Awa",
            last_name="Diop",
            email="awa.diop@ecole.sn",
            phone="771234567",
            classe="L1",
        )

    def test_protected_views_redirect_anonymous_users_to_login(self):
        paths = [
            reverse("students:list"),
            reverse("students:detail", args=[self.student.id]),
            reverse("students:by_class", args=["L1"]),
            reverse("students:create"),
            reverse("students:update", args=[self.student.id]),
            reverse("students:delete", args=[self.student.id]),
            reverse("teachers:list"),
            reverse("pages:home"),
        ]

        for path in paths:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 302)
                self.assertEqual(
                    response.url,
                    f"{reverse('accounts:login')}?next={path}",
                )

    def test_about_page_remains_public(self):
        response = self.client.get(reverse("pages:about"))

        self.assertEqual(response.status_code, 200)


class PermissionRequiredViewTests(TestCase):
    def setUp(self):
        self.student = Student.objects.create(
            first_name="Awa",
            last_name="Diop",
            email="awa.diop@ecole.sn",
            phone="771234567",
            classe="L1",
        )
        self.groups = {
            "CONSULTATION": create_role_group(
                "CONSULTATION",
                {"view_student"},
            ),
            "ENSEIGNANTS": create_role_group(
                "ENSEIGNANTS",
                {"view_student", "add_student", "change_student"},
            ),
            "DIRECTION": create_role_group(
                "DIRECTION",
                {
                    "view_student",
                    "add_student",
                    "change_student",
                    "delete_student",
                },
            ),
        }

    def login_as_group(self, group_name):
        user = get_user_model().objects.create_user(username=group_name.lower())
        user.groups.add(self.groups[group_name])
        self.client.force_login(user)

    def test_consultation_can_view_but_cannot_create_students(self):
        self.login_as_group("CONSULTATION")
        for path in (
            reverse("students:list"),
            reverse("students:detail", args=[self.student.id]),
            reverse("students:by_class", args=["L1"]),
            reverse("teachers:list"),
        ):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

        list_response = self.client.get(reverse("students:list"))
        detail_response = self.client.get(
            reverse("students:detail", args=[self.student.id])
        )
        self.assertNotContains(list_response, "Inscrire un étudiant")
        self.assertNotContains(detail_response, "Modifier")
        self.assertNotContains(detail_response, "Supprimer")

        response = self.client.get(reverse("students:create"))
        self.assertEqual(response.status_code, 403)

    def test_enseignants_can_create_and_update_but_cannot_delete(self):
        self.login_as_group("ENSEIGNANTS")

        self.assertEqual(
            self.client.get(reverse("students:create")).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(
                reverse("students:update", args=[self.student.id])
            ).status_code,
            200,
        )
        list_response = self.client.get(reverse("students:list"))
        detail_response = self.client.get(
            reverse("students:detail", args=[self.student.id])
        )
        self.assertContains(list_response, "Inscrire un étudiant")
        self.assertContains(detail_response, "Modifier")
        self.assertNotContains(detail_response, "Supprimer")
        self.assertEqual(
            self.client.get(
                reverse("students:delete", args=[self.student.id])
            ).status_code,
            403,
        )

    def test_direction_can_access_all_student_views(self):
        self.login_as_group("DIRECTION")
        paths = [
            reverse("students:list"),
            reverse("students:detail", args=[self.student.id]),
            reverse("students:by_class", args=["L1"]),
            reverse("students:create"),
            reverse("students:update", args=[self.student.id]),
            reverse("students:delete", args=[self.student.id]),
            reverse("teachers:list"),
        ]

        for path in paths:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

        self.assertContains(
            self.client.get(reverse("students:list")),
            "Inscrire un étudiant",
        )
        detail_response = self.client.get(
            reverse("students:detail", args=[self.student.id])
        )
        self.assertContains(detail_response, "Modifier")
        self.assertContains(detail_response, "Supprimer")
        self.assertTrue(Student.objects.filter(pk=self.student.pk).exists())

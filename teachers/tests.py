from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.test import TestCase
from django.urls import reverse

from .models import Teacher


ROLE_PERMISSIONS = {
    "CONSULTATION": (
        {"view_student"},
        {"view_teacher"},
    ),
    "ENSEIGNANTS": (
        {"view_student", "add_student", "change_student"},
        {"view_teacher", "add_teacher", "change_teacher"},
    ),
    "DIRECTION": (
        {"view_student", "add_student", "change_student", "delete_student"},
        {"view_teacher", "add_teacher", "change_teacher", "delete_teacher"},
    ),
}


def create_role_group(name):
    group, _ = Group.objects.get_or_create(name=name)
    student_permissions, teacher_permissions = ROLE_PERMISSIONS[name]
    permissions = list(
        Permission.objects.filter(
            content_type__app_label="students",
            codename__in=student_permissions,
        )
    )
    permissions.extend(
        Permission.objects.filter(
            content_type__app_label="teachers",
            codename__in=teacher_permissions,
        )
    )
    group.permissions.set(permissions)
    return group


class TeacherCrudTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="direction")
        user.groups.add(create_role_group("DIRECTION"))
        self.client.force_login(user)

    def test_duplicate_email_is_rejected_without_inserting_teacher(self):
        Teacher.objects.create(
            first_name="Fatou",
            last_name="Sow",
            email="fatou.sow@isepat.edu.sn",
            subject="Mathématiques",
        )

        response = self.client.post(
            reverse("teachers:create"),
            {
                "first_name": "Aminata",
                "last_name": "Fall",
                "email": "fatou.sow@isepat.edu.sn",
                "subject": "Informatique",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("email", response.context["form"].errors)
        self.assertEqual(Teacher.objects.count(), 1)

    def test_teacher_create(self):
        response = self.client.post(
            reverse("teachers:create"),
            {
                "first_name": "Fatou",
                "last_name": "Sow",
                "email": "fatou.sow@isepat.edu.sn",
                "subject": "Mathématiques",
            },
        )
        self.assertRedirects(response, reverse("teachers:list"))
        self.assertTrue(Teacher.objects.filter(email="fatou.sow@isepat.edu.sn").exists())

    def test_teacher_email_must_use_isepat_domain(self):
        response = self.client.post(
            reverse("teachers:create"),
            {
                "first_name": "Fatou",
                "last_name": "Sow",
                "email": "fatou.sow@ecole.sn",
                "subject": "Mathématiques",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("email", response.context["form"].errors)
        self.assertEqual(Teacher.objects.count(), 0)

    def test_teacher_update_uses_existing_record(self):
        teacher = Teacher.objects.create(
            first_name="Fatou",
            last_name="Sow",
            email="fatou.sow@isepat.edu.sn",
            subject="Mathématiques",
        )

        response = self.client.post(
            reverse("teachers:update", args=[teacher.id]),
            {
                "first_name": "Fatou",
                "last_name": "Sow",
                "email": "fatou.sow@isepat.edu.sn",
                "subject": "Informatique",
            },
        )

        self.assertRedirects(response, reverse("teachers:list"))
        teacher.refresh_from_db()
        self.assertEqual(teacher.subject, "Informatique")
        self.assertEqual(Teacher.objects.count(), 1)

    def test_teacher_delete_requires_confirmation_and_post(self):
        teacher = Teacher.objects.create(
            first_name="Fatou",
            last_name="Sow",
            email="fatou.sow@isepat.edu.sn",
            subject="Mathématiques",
        )

        response = self.client.get(
            reverse("teachers:delete", args=[teacher.id])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Confirmer")
        self.assertTrue(Teacher.objects.filter(pk=teacher.pk).exists())

        response = self.client.post(
            reverse("teachers:delete", args=[teacher.id])
        )
        self.assertRedirects(response, reverse("teachers:list"))
        self.assertFalse(Teacher.objects.filter(pk=teacher.pk).exists())


class TeacherPermissionTests(TestCase):
    def setUp(self):
        self.teacher = Teacher.objects.create(
            first_name="Fatou",
            last_name="Sow",
            email="fatou.sow@isepat.edu.sn",
            subject="Mathématiques",
        )

    def login_as_group(self, group_name):
        user = get_user_model().objects.create_user(username=group_name.lower())
        user.groups.add(create_role_group(group_name))
        self.client.force_login(user)

    def test_consultation_cannot_manage_teachers(self):
        self.login_as_group("CONSULTATION")

        self.assertEqual(self.client.get(reverse("teachers:list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("teachers:create")).status_code, 403)
        self.assertEqual(
            self.client.get(reverse("teachers:update", args=[self.teacher.id])).status_code,
            403,
        )
        self.assertEqual(
            self.client.get(reverse("teachers:delete", args=[self.teacher.id])).status_code,
            403,
        )

    def test_enseignants_can_create_and_update_but_not_delete(self):
        self.login_as_group("ENSEIGNANTS")

        self.assertEqual(self.client.get(reverse("teachers:create")).status_code, 200)
        self.assertEqual(
            self.client.get(reverse("teachers:update", args=[self.teacher.id])).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse("teachers:delete", args=[self.teacher.id])).status_code,
            403,
        )

    def test_direction_can_access_teacher_crud(self):
        self.login_as_group("DIRECTION")

        for path in (
            reverse("teachers:list"),
            reverse("teachers:create"),
            reverse("teachers:update", args=[self.teacher.id]),
            reverse("teachers:delete", args=[self.teacher.id]),
        ):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

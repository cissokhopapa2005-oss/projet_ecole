from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AuthenticationViewTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="enseignant",
            password="MotDePasseSolide-2026",
        )

    def test_login_page_renders(self):
        response = self.client.get(reverse("accounts:login"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Connexion à School Manager")
        self.assertContains(response, "csrfmiddlewaretoken")

    def test_invalid_credentials_show_error(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": self.user.username, "password": "incorrect"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Identifiants incorrects.")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_valid_login_redirects_to_home(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": self.user.username, "password": "MotDePasseSolide-2026"},
        )

        self.assertRedirects(response, reverse("pages:home"))
        self.assertIn("_auth_user_id", self.client.session)

    def test_logout_requires_post_and_ends_session(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)

        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("accounts:login"))
        self.assertNotIn("_auth_user_id", self.client.session)

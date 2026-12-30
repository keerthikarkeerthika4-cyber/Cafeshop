from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AuthPageTests(TestCase):
    """The landing page and auth pages render correctly."""

    def test_site_pages_render(self):
        for name in [
            "home",
            "index",
            "menu",
            "combos",
            "reviews",
            "about",
            "locations",
            "contact",
        ]:
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)

    def test_anonymous_landing_page_shows_auth_links(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, reverse("accounts:login"))
        self.assertContains(response, reverse("accounts:signup"))
        self.assertContains(response, "Sign In")
        self.assertContains(response, "Sign Up")
        self.assertNotContains(response, "Logout")

    def test_login_and_signup_pages_render(self):
        for name in ("accounts:login", "accounts:signup"):
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'name="csrfmiddlewaretoken"')


class SignUpTests(TestCase):
    def test_signup_creates_user_with_hashed_password(self):
        response = self.client.post(
            reverse("accounts:signup"),
            {
                "username": "meera",
                "password1": "Saffron$Latte2026",
                "password2": "Saffron$Latte2026",
            },
        )
        self.assertRedirects(response, reverse("accounts:login"))
        user = User.objects.get(username="meera")
        self.assertTrue(user.check_password("Saffron$Latte2026"))
        # The raw password must never be stored.
        self.assertNotEqual(user.password, "Saffron$Latte2026")
        self.assertNotIn("Saffron$Latte2026", user.password)
        self.assertTrue(user.password.startswith("pbkdf2_"))

    def test_signup_rejects_duplicate_username(self):
        User.objects.create_user(username="meera", password="Saffron$Latte2026")
        response = self.client.post(
            reverse("accounts:signup"),
            {
                "username": "meera",
                "password1": "Another$Latte2026",
                "password2": "Another$Latte2026",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already exists")
        self.assertEqual(User.objects.filter(username="meera").count(), 1)

    def test_signup_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse("accounts:signup"),
            {
                "username": "arjun",
                "password1": "Saffron$Latte2026",
                "password2": "Different$Latte2026",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="arjun").exists())

    def test_signup_rejects_weak_password(self):
        response = self.client.post(
            reverse("accounts:signup"),
            {"username": "kabir", "password1": "12345", "password2": "12345"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="kabir").exists())
        self.assertContains(response, "too short")

    def test_signup_rejects_invalid_username_characters(self):
        response = self.client.post(
            reverse("accounts:signup"),
            {
                "username": "bad name!",
                "password1": "Saffron$Latte2026",
                "password2": "Saffron$Latte2026",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="bad name!").exists())

    def test_signup_requires_csrf_token(self):
        client = self.client_class(enforce_csrf_checks=True)
        response = client.post(
            reverse("accounts:signup"),
            {
                "username": "nisha",
                "password1": "Saffron$Latte2026",
                "password2": "Saffron$Latte2026",
            },
        )
        self.assertEqual(response.status_code, 403)
        self.assertFalse(User.objects.filter(username="nisha").exists())


class LoginLogoutTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="meera", password="Saffron$Latte2026"
        )

    def test_valid_login_redirects_home_and_shows_username(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "meera", "password": "Saffron$Latte2026"},
            follow=True,
        )
        self.assertRedirects(response, reverse("home"))
        self.assertTrue(response.context["user"].is_authenticated)
        self.assertContains(response, "meera")
        self.assertContains(response, "Logout")
        self.assertContains(response, "Welcome back")

    def test_login_honours_next_parameter(self):
        response = self.client.post(
            reverse("accounts:login") + "?next=/menu.html",
            {"username": "meera", "password": "Saffron$Latte2026"},
        )
        self.assertRedirects(response, "/menu.html")

    def test_wrong_password_is_rejected(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "meera", "password": "WrongPassword!23"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "don&#x27;t match our records")
        self.assertFalse(response.context["user"].is_authenticated)

    def test_unknown_username_is_rejected(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "nobody", "password": "Saffron$Latte2026"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["user"].is_authenticated)

    def test_authenticated_user_is_redirected_away_from_login(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("accounts:login"))
        self.assertRedirects(response, reverse("home"))

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)

    def test_logout_signs_user_out(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("accounts:logout"), follow=True)
        self.assertRedirects(response, reverse("home"))
        self.assertFalse(response.context["user"].is_authenticated)
        self.assertContains(response, "signed out")
        self.assertContains(response, "Sign In")

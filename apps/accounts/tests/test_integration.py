from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from apps.accounts.models import Profile

User = get_user_model()


def create_profile(user):
    return Profile.objects.create(user=user)


class RegistrationIntegrationTests(TestCase):

    def test_user_registration_creates_profile(self):
        response = self.client.post(reverse("signup"), {
            "email": "integration@test.com",
            "username": "integrationuser",
            "password1": "StrongPassword123",
            "password2": "StrongPassword123",
        })

        self.assertEqual(response.status_code, 302)

        user = User.objects.get(email="integration@test.com")
        profile = Profile.objects.get(user=user)

        self.assertIsNotNone(profile)


class LoginIntegrationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="login@test.com",
            username="loginuser",
            password="password123"
        )

        create_profile(self.user)

    def test_login_and_redirect(self):
        response = self.client.post(reverse("login"), {
            "username": "login@test.com",
            "password": "password123",
        })

        self.assertEqual(response.status_code, 302)
        self.assertTrue("_auth_user_id" in self.client.session)


class LogoutIntegrationTests(TestCase):

    def test_logout_session_destroyed(self):
        user = User.objects.create_user(
            email="logout@test.com",
            username="logoutuser",
            password="password123"
        )

        create_profile(user)

        self.client.force_login(user)

        response = self.client.post(reverse("logout"))

        self.assertEqual(response.status_code, 302)
        self.assertFalse("_auth_user_id" in self.client.session)


class ProfileMiddlewareIntegrationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="middleware@test.com",
            username="middlewareuser",
            password="password123"
        )

        self.profile = create_profile(self.user)

    def test_incomplete_profile_redirect(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("profile_detail"))

        self.assertEqual(response.status_code, 302)

    def test_completed_profile_access(self):
        self.client.force_login(self.user)

        self.profile.full_name = "John Doe"
        self.profile.phone_number = "9876543210"
        self.profile.address_line_1 = "Street 1"
        self.profile.city = "Ahmedabad"
        self.profile.state = "Gujarat"
        self.profile.postal_code = "380001"
        self.profile.is_profile_completed = True
        self.profile.save()

        response = self.client.get(reverse("profile_detail"))

        self.assertEqual(response.status_code, 200)


class ProfileUpdateIntegrationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="update@test.com",
            username="updateuser",
            password="password123"
        )

        self.profile = create_profile(self.user)

    def test_profile_update_flow(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse("profile_edit"), {
            "full_name": "John Doe",
            "phone_number": "9876543210",
            "address_line_1": "Street 1",
            "city": "Ahmedabad",
            "state": "Gujarat",
            "postal_code": "380001",
        })

        self.profile.refresh_from_db()

        self.assertTrue(self.profile.is_profile_completed)
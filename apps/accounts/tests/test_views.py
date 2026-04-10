from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from apps.accounts.models import Profile

User = get_user_model()


def complete_profile(user):
    profile, _ = Profile.objects.get_or_create(user=user)

    profile.full_name = "Test User"
    profile.phone_number = "9876543210"
    profile.address_line_1 = "Street"
    profile.city = "Delhi"
    profile.state = "Delhi"
    profile.postal_code = "110001"
    profile.is_profile_completed = True
    profile.save()

    return profile


class SignUpViewTests(TestCase):

    def test_signup_success(self):
        response = self.client.post(reverse("signup"), {
            "email": "new@test.com",
            "username": "newuser",
            "password1": "StrongPassword123",
            "password2": "StrongPassword123",
        })

        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(email="new@test.com").exists())

    def test_signup_invalid_data(self):
        response = self.client.post(reverse("signup"), {
            "email": "bademail",
            "username": "ab",
            "password1": "123",
            "password2": "456",
        })

        self.assertEqual(response.status_code, 200)

    def test_authenticated_user_redirected_from_signup(self):
        user = User.objects.create_user(
            email="test@test.com",
            username="testuser",
            password="password123"
        )

        complete_profile(user)

        self.client.force_login(user)

        response = self.client.get(reverse("signup"))

        self.assertEqual(response.status_code, 302)


class LoginViewTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="user@test.com",
            username="testuser",
            password="password123"
        )

        complete_profile(self.user)

    def test_login_success(self):
        response = self.client.post(reverse("login"), {
            "username": "user@test.com",
            "password": "password123"
        })

        self.assertEqual(response.status_code, 302)

    def test_login_invalid_credentials(self):
        response = self.client.post(reverse("login"), {
            "username": "user@test.com",
            "password": "wrongpassword"
        })

        self.assertEqual(response.status_code, 200)


class LogoutViewTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="user@test.com",
            username="testuser",
            password="password123"
        )

        complete_profile(self.user)

    def test_logout_redirect(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse("logout"))

        self.assertEqual(response.status_code, 302)


class ProfileUpdateViewTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="profile@test.com",
            username="profileuser",
            password="password123"
        )

        self.profile = complete_profile(self.user)

    def test_login_required(self):
        response = self.client.get(reverse("profile_edit"))
        self.assertEqual(response.status_code, 302)

    def test_profile_update_success(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse("profile_edit"), {
            "full_name": "John Doe",
            "phone_number": "9876543210",
            "address_line_1": "Street 1",
            "address_line_2": "Area",
            "city": "Ahmedabad",
            "state": "Gujarat",
            "postal_code": "380001",
        })

        self.profile.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertTrue(self.profile.is_profile_completed)


class ProfileDetailViewTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="detail@test.com",
            username="detailuser",
            password="password123"
        )

        complete_profile(self.user)

    def test_login_required(self):
        response = self.client.get(reverse("profile_detail"))
        self.assertEqual(response.status_code, 302)

    def test_profile_view_authenticated(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("profile_detail"))

        self.assertEqual(response.status_code, 200)
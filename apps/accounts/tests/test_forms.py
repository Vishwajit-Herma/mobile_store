from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.accounts.forms import (
    EmailAuthenticationForm,
    SignUpForm,
    ProfileUpdateForm,
)
from apps.accounts.models import Profile

User = get_user_model()


class EmailAuthenticationFormTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="test@test.com", username="testuser", password="password123"
        )

    def test_valid_login(self):
        form = EmailAuthenticationForm(
            data={
                "username": "test@test.com",
                "password": "password123",
            }
        )
        self.assertTrue(form.is_valid())

    def test_invalid_email_login(self):
        form = EmailAuthenticationForm(
            data={
                "username": "wrong@test.com",
                "password": "password123",
            }
        )
        self.assertFalse(form.is_valid())

    def test_invalid_password(self):
        form = EmailAuthenticationForm(
            data={
                "username": "test@test.com",
                "password": "wrongpass",
            }
        )
        self.assertFalse(form.is_valid())

    def test_inactive_user(self):
        self.user.is_active = False
        self.user.save()

        form = EmailAuthenticationForm(
            data={
                "username": "test@test.com",
                "password": "password123",
            }
        )
        self.assertFalse(form.is_valid())


class SignUpFormTests(TestCase):

    def test_valid_signup(self):
        form = SignUpForm(
            data={
                "email": "new@test.com",
                "username": "newuser",
                "password1": "StrongPassword123",
                "password2": "StrongPassword123",
            }
        )

        self.assertTrue(form.is_valid())

    def test_duplicate_email(self):
        User.objects.create_user(
            email="dup@test.com", username="user1", password="password123"
        )

        form = SignUpForm(
            data={
                "email": "dup@test.com",
                "username": "user2",
                "password1": "StrongPassword123",
                "password2": "StrongPassword123",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_username_too_short(self):
        form = SignUpForm(
            data={
                "email": "test2@test.com",
                "username": "abc",
                "password1": "StrongPassword123",
                "password2": "StrongPassword123",
            }
        )

        self.assertFalse(form.is_valid())

    def test_username_not_alphanumeric(self):
        form = SignUpForm(
            data={
                "email": "test3@test.com",
                "username": "user!!",
                "password1": "StrongPassword123",
                "password2": "StrongPassword123",
            }
        )

        self.assertFalse(form.is_valid())

    def test_password_mismatch(self):
        form = SignUpForm(
            data={
                "email": "test4@test.com",
                "username": "validuser",
                "password1": "Password123",
                "password2": "Password456",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("password2", form.errors)


class ProfileUpdateFormTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="profile@test.com", username="profileuser", password="password123"
        )
        self.profile = Profile.objects.create(user=self.user)

    def test_valid_profile_update(self):
        form = ProfileUpdateForm(
            data={
                "full_name": "John Doe",
                "phone_number": "9876543210",
                "address_line_1": "Street 1",
                "address_line_2": "Area",
                "city": "Ahmedabad",
                "state": "Gujarat",
                "postal_code": "380001",
            },
            instance=self.profile,
        )

        self.assertTrue(form.is_valid())

    def test_invalid_full_name(self):
        form = ProfileUpdateForm(
            data={
                "full_name": "John",
            },
            instance=self.profile,
        )

        self.assertFalse(form.is_valid())
        self.assertIn("full_name", form.errors)

    def test_invalid_phone_number_letters(self):
        form = ProfileUpdateForm(
            data={
                "phone_number": "98abc43210",
            },
            instance=self.profile,
        )

        self.assertFalse(form.is_valid())

    def test_invalid_phone_length(self):
        form = ProfileUpdateForm(
            data={
                "phone_number": "12345",
            },
            instance=self.profile,
        )

        self.assertFalse(form.is_valid())

    def test_invalid_postal_code(self):
        form = ProfileUpdateForm(
            data={
                "postal_code": "12ab56",
            },
            instance=self.profile,
        )

        self.assertFalse(form.is_valid())

    def test_invalid_postal_code_length(self):
        form = ProfileUpdateForm(
            data={
                "postal_code": "1234567",
            },
            instance=self.profile,
        )

        self.assertFalse(form.is_valid())

    def test_invalid_city(self):
        form = ProfileUpdateForm(
            data={
                "city": "Ahmedabad123",
            },
            instance=self.profile,
        )

        self.assertFalse(form.is_valid())

    def test_invalid_state(self):
        form = ProfileUpdateForm(
            data={
                "state": "Gujarat123",
            },
            instance=self.profile,
        )

        self.assertFalse(form.is_valid())

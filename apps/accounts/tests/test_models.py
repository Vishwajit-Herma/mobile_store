from django.test import TestCase
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.contrib.auth import get_user_model

from apps.accounts.models import Profile

User = get_user_model()


def create_profile(user):
    return Profile.objects.create(user=user)


class UserModelTests(TestCase):

    def test_create_user(self):
        user = User.objects.create_user(
            email="test@test.com",
            username="testuser",
            password="password123",
        )

        create_profile(user)

        self.assertEqual(user.email, "test@test.com")
        self.assertTrue(user.check_password("password123"))

    def test_email_is_lowercased(self):
        user = User.objects.create_user(
            email="TEST@TEST.COM",
            username="testuser",
            password="password123",
        )

        create_profile(user)

        self.assertEqual(user.email, "test@test.com")

    def test_username_required(self):
        user = User(email="test@test.com")

        with self.assertRaises(ValidationError):
            user.full_clean()

    def test_is_admin_property(self):
        user = User.objects.create_user(
            email="admin@test.com",
            username="adminuser",
            password="password123",
            role=User.Role.ADMIN,
        )

        create_profile(user)

        self.assertTrue(user.is_admin)
        self.assertFalse(user.is_customer)

    def test_is_customer_property(self):
        user = User.objects.create_user(
            email="cust@test.com",
            username="custuser",
            password="password123",
        )

        create_profile(user)

        self.assertTrue(user.is_customer)
        self.assertFalse(user.is_admin)

    def test_user_string_representation(self):
        user = User.objects.create_user(
            email="test@test.com",
            username="testuser",
            password="password123",
        )

        create_profile(user)

        self.assertEqual(str(user), "testuser (CUSTOMER)")


class ProfileModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="profile@test.com",
            username="profileuser",
            password="password123",
        )

        self.profile = create_profile(self.user)

    def test_profile_created(self):
        self.assertEqual(self.profile.user, self.user)

    def test_profile_string_representation(self):
        self.assertEqual(str(self.profile), "Profile of profileuser")

    def test_get_absolute_url(self):
        url = self.profile.get_absolute_url()
        self.assertEqual(url, reverse("profile_detail"))

    def test_profile_complete_valid(self):
        self.profile.full_name = "John Doe"
        self.profile.phone_number = "9876543210"
        self.profile.address_line_1 = "Street 1"
        self.profile.city = "Ahmedabad"
        self.profile.state = "Gujarat"
        self.profile.postal_code = "380001"
        self.profile.is_profile_completed = True

        self.profile.save()

        self.assertTrue(self.profile.is_profile_completed)

    def test_profile_complete_missing_full_name(self):
        self.profile.phone_number = "9876543210"
        self.profile.address_line_1 = "Street 1"
        self.profile.city = "Ahmedabad"
        self.profile.state = "Gujarat"
        self.profile.postal_code = "380001"
        self.profile.is_profile_completed = True

        with self.assertRaises(ValidationError):
            self.profile.full_clean()

    def test_invalid_phone_number(self):
        self.profile.phone_number = "12345"

        with self.assertRaises(ValidationError):
            self.profile.full_clean()

    def test_invalid_postal_code(self):
        self.profile.postal_code = "abc123"

        with self.assertRaises(ValidationError):
            self.profile.full_clean()

    def test_admin_profile_completion_not_required(self):
        admin = User.objects.create_user(
            email="admin@test.com",
            username="admin",
            password="password123",
            role=User.Role.ADMIN,
        )

        profile = create_profile(admin)

        profile.is_profile_completed = True

        # should not raise validation error
        profile.full_clean()
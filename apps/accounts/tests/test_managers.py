from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()


class UserManagerTests(TestCase):

    def test_create_user_success(self):
        user = User.objects.create_user(
            email="test@test.com",
            username="testuser",
            password="password123"
        )

        self.assertEqual(user.email, "test@test.com")
        self.assertEqual(user.username, "testuser")
        self.assertTrue(user.check_password("password123"))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_email_is_normalized(self):
        user = User.objects.create_user(
            email="TEST@TEST.COM",
            username="testuser",
            password="password123"
        )

        self.assertEqual(user.email, "test@test.com")

    def test_create_user_without_email(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(
                email="",
                username="testuser",
                password="password123"
            )

    def test_create_user_without_username(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(
                email="test@test.com",
                username="",
                password="password123"
            )

    def test_create_superuser(self):
        admin = User.objects.create_superuser(
            email="admin@test.com",
            username="adminuser",
            password="password123"
        )

        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)
        self.assertEqual(admin.role, "ADMIN")

    def test_superuser_password_is_hashed(self):
        admin = User.objects.create_superuser(
            email="admin@test.com",
            username="adminuser",
            password="password123"
        )

        self.assertTrue(admin.check_password("password123"))
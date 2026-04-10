from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from apps.catalog.models import (
    Brand,
    Mobile,
    RAM,
    Storage,
    Processor,
    MobileSpecification,
    Wishlist,
)
from apps.accounts.models import Profile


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


User = get_user_model()


class CatalogViewTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="user@test.com", username="testuser", password="password123"
        )

        complete_profile(self.user)

        self.client.login(email="user@test.com", password="password123")

        self.brand = Brand.objects.create(name="Samsung")

        self.mobile = Mobile.objects.create(
            brand=self.brand,
            name="Galaxy S23",
            price=70000,
            stock=10,
        )

        ram = RAM.objects.create(size=8)
        storage = Storage.objects.create(size=128)
        processor = Processor.objects.create(
            name="Snapdragon 8", manufacturer="Qualcomm"
        )

        MobileSpecification.objects.create(
            mobile=self.mobile,
            ram=ram,
            storage=storage,
            processor=processor,
            battery_capacity=5000,
            display_size=6.5,
        )

    def test_mobile_list_view(self):
        self.client.login(email="user@test.com", password="password123")

        response = self.client.get(reverse("catalog:mobile_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Galaxy S23")

    def test_mobile_detail_view(self):
        self.client.login(email="user@test.com", password="password123")
        response = self.client.get(
            reverse("catalog:mobile_detail", args=[self.mobile.slug])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.mobile.name)

    def test_brand_filter(self):
        self.client.login(email="user@test.com", password="password123")
        response = self.client.get(
            reverse("catalog:mobile_list") + f"?brand={self.brand.slug}"
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Galaxy S23")

    def test_invalid_mobile_detail(self):
        self.client.login(email="user@test.com", password="password123")
        response = self.client.get(
            reverse("catalog:mobile_detail", args=["invalid-slug"])
        )

        self.assertEqual(response.status_code, 404)


class WishlistViewTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="user@test.com", username="testuser", password="password123"
        )
        complete_profile(self.user)

        brand = Brand.objects.create(name="Apple")

        self.mobile = Mobile.objects.create(
            brand=brand,
            name="iPhone 15",
            price=90000,
            stock=5,
        )

        ram = RAM.objects.create(size=6)
        storage = Storage.objects.create(size=128)
        processor = Processor.objects.create(name="A17", manufacturer="Apple")

        MobileSpecification.objects.create(
            mobile=self.mobile,
            ram=ram,
            storage=storage,
            processor=processor,
            battery_capacity=4000,
            display_size=6.1,
        )

    def test_add_to_wishlist_requires_login(self):
        response = self.client.post(
            reverse("catalog:add_to_wishlist", args=[self.mobile.id])
        )

        self.assertEqual(response.status_code, 302)

    def test_add_to_wishlist(self):
        self.client.login(email="user@test.com", password="password123")

        self.client.post(reverse("catalog:add_to_wishlist", args=[self.mobile.id]))

        self.assertEqual(
            Wishlist.objects.filter(user=self.user, mobile=self.mobile).count(), 1
        )

    def test_remove_from_wishlist(self):
        self.client.login(email="user@test.com", password="password123")

        Wishlist.objects.create(user=self.user, mobile=self.mobile)

        self.client.post(reverse("catalog:remove_from_wishlist", args=[self.mobile.id]))

        self.assertFalse(
            Wishlist.objects.filter(user=self.user, mobile=self.mobile).exists()
        )


class CompareViewsTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="test@test.com", username="testuser", password="password123"
        )

        complete_profile(self.user)
        self.client.login(email="test@test.com", password="password123")

        brand = Brand.objects.create(name="Samsung")

        self.mobile1 = Mobile.objects.create(
            brand=brand,
            name="Galaxy S23",
            price=70000,
            stock=10,
        )

        self.mobile2 = Mobile.objects.create(
            brand=brand,
            name="Galaxy S24",
            price=80000,
            stock=10,
        )

        ram = RAM.objects.create(size=8)
        storage = Storage.objects.create(size=128)
        processor = Processor.objects.create(
            name="Snapdragon 8 Gen 3", manufacturer="Qualcomm"
        )

        for mobile in [self.mobile1, self.mobile2]:
            MobileSpecification.objects.create(
                mobile=mobile,
                ram=ram,
                storage=storage,
                processor=processor,
                battery_capacity=5000,
                display_size=6.5,
                front_camera_mp=12,
                back_camera_mp=50,
            )

    def set_compare_session(self, ids):
        session = self.client.session
        session["compare_list"] = [str(i) for i in ids]
        session.save()

    def test_add_single_to_compare(self):
        response = self.client.get(
            reverse("catalog:add_single_to_compare", args=[self.mobile1.id])
        )

        session = self.client.session
        self.assertIn(str(self.mobile1.id), session["compare_list"])
        self.assertEqual(response.status_code, 302)

    def test_add_duplicate_mobile(self):
        self.set_compare_session([self.mobile1.id])

        self.client.get(
            reverse("catalog:add_single_to_compare", args=[self.mobile1.id])
        )

        session = self.client.session
        self.assertEqual(len(session["compare_list"]), 1)

    def test_compare_max_limit(self):
        self.set_compare_session([1, 2, 3, 4])

        response = self.client.get(
            reverse("catalog:add_single_to_compare", args=[self.mobile1.id])
        )

        self.assertEqual(response.status_code, 302)

    def test_compare_view_success(self):
        self.set_compare_session([self.mobile1.id, self.mobile2.id])

        response = self.client.get(reverse("catalog:compare"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Galaxy S23")
        self.assertContains(response, "Galaxy S24")

    def test_compare_less_than_two(self):
        self.set_compare_session([self.mobile1.id])

        response = self.client.get(reverse("catalog:compare"))

        self.assertEqual(response.status_code, 302)

    def test_remove_from_compare(self):
        self.set_compare_session([self.mobile1.id, self.mobile2.id])

        self.client.get(reverse("catalog:remove_from_compare", args=[self.mobile1.id]))

        session = self.client.session
        self.assertNotIn(str(self.mobile1.id), session["compare_list"])

    def test_clear_compare(self):
        self.set_compare_session([self.mobile1.id, self.mobile2.id])

        self.client.get(reverse("catalog:clear_compare"))

        session = self.client.session
        self.assertEqual(session["compare_list"], [])

from django.test import TestCase
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.contrib.auth import get_user_model

from apps.catalog.models import (
    Brand,
    Mobile,
    MobileImage,
    RAM,
    Storage,
    Processor,
    MobileSpecification,
    Wishlist,
)

User = get_user_model()


class BrandModelTests(TestCase):

    def test_slug_is_auto_created(self):
        brand = Brand.objects.create(name="Samsung")
        self.assertEqual(brand.slug, "samsung")

    def test_brand_str(self):
        brand = Brand.objects.create(name="Xiaomi")
        self.assertEqual(str(brand), "Xiaomi")

    def test_cannot_delete_brand_with_mobiles(self):
        brand = Brand.objects.create(name="Samsung")

        Mobile.objects.create(
            brand=brand,
            name="Galaxy S23",
            price=70000,
            stock=10,
        )

        with self.assertRaises(ValidationError):
            brand.delete()

class MobileModelTests(TestCase):

    def setUp(self):
        self.brand = Brand.objects.create(name="Samsung")

    def test_mobile_creation(self):
        mobile = Mobile.objects.create(
            brand=self.brand,
            name="Galaxy S23",
            price=70000,
            stock=5,
        )
        self.assertEqual(mobile.brand.name, "Samsung")

    def test_slug_auto_generation(self):
        mobile = Mobile.objects.create(
            brand=self.brand,
            name="Galaxy S23",
            price=70000,
            stock=5,
        )
        self.assertTrue(mobile.slug.startswith("samsung-galaxy-s23"))

    def test_price_validation(self):
        mobile = Mobile(
            brand=self.brand,
            name="Bad Mobile",
            price=-1,
            stock=5,
        )

        with self.assertRaises(ValidationError):
            mobile.full_clean()

    def test_stock_validation(self):
        mobile = Mobile(
            brand=self.brand,
            name="Bad Stock",
            price=10000,
            stock=-5,
        )

        with self.assertRaises(ValidationError):
            mobile.full_clean()

    def test_auto_availability(self):
        mobile = Mobile.objects.create(
            brand=self.brand,
            name="Galaxy S23",
            price=70000,
            stock=0,
        )

        self.assertFalse(mobile.is_available)

    def test_mobile_str(self):
        mobile = Mobile.objects.create(
            brand=self.brand,
            name="Galaxy S23",
            price=70000,
            stock=5,
        )

        self.assertEqual(str(mobile), "Samsung Galaxy S23")


class MobileImageTests(TestCase):

    def setUp(self):
        brand = Brand.objects.create(name="Samsung")
        self.mobile = Mobile.objects.create(
            brand=brand,
            name="Galaxy S23",
            price=70000,
            stock=5,
        )

    def test_primary_image(self):
        img1 = MobileImage.objects.create(
            mobile=self.mobile,
            image="test.jpg",
            is_primary=True
        )

        self.assertEqual(self.mobile.primary_image, img1)

    def test_only_one_primary_image(self):
        MobileImage.objects.create(
            mobile=self.mobile,
            image="test.jpg",
            is_primary=True
        )

        img2 = MobileImage(
            mobile=self.mobile,
            image="test2.jpg",
            is_primary=True
        )

        with self.assertRaises(ValidationError):
            img2.full_clean()


class SpecificationModelTests(TestCase):

    def setUp(self):
        self.brand = Brand.objects.create(name="Samsung")

        self.ram = RAM.objects.create(size=8)
        self.storage = Storage.objects.create(size=128)
        self.processor = Processor.objects.create(
            name="Snapdragon 8",
            manufacturer="Qualcomm"
        )

    def create_mobile(self, name="Galaxy S23"):
        return Mobile.objects.create(
            brand=self.brand,
            name=name,
            price=70000,
            stock=5,
        )

    def test_valid_specification(self):
        mobile = self.create_mobile()

        spec = MobileSpecification.objects.create(
            mobile=mobile,
            ram=self.ram,
            storage=self.storage,
            processor=self.processor,
            battery_capacity=5000,
            display_size=6.5,
        )

        self.assertEqual(spec.mobile, mobile)

    def test_display_size_validation(self):
        mobile = self.create_mobile("Galaxy S24")

        spec = MobileSpecification(
            mobile=mobile,
            ram=self.ram,
            storage=self.storage,
            processor=self.processor,
            battery_capacity=5000,
            display_size=-1,
        )

        with self.assertRaises(ValidationError):
            spec.full_clean()

    def test_battery_validation(self):
        mobile = self.create_mobile("Galaxy S25")

        spec = MobileSpecification(
            mobile=mobile,
            ram=self.ram,
            storage=self.storage,
            processor=self.processor,
            battery_capacity=-100,
            display_size=6.5,
        )

        with self.assertRaises(ValidationError):
            spec.full_clean()

class WishlistModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="user@test.com",
            username="testuser",
            password="password123"
        )

        brand = Brand.objects.create(name="Samsung")

        self.mobile = Mobile.objects.create(
            brand=brand,
            name="Galaxy S23",
            price=70000,
            stock=5,
        )

    def test_add_to_wishlist(self):
        item = Wishlist.objects.create(
            user=self.user,
            mobile=self.mobile
        )

        self.assertEqual(item.user, self.user)

    def test_unique_wishlist_constraint(self):
        Wishlist.objects.create(user=self.user, mobile=self.mobile)

        with self.assertRaises(IntegrityError):
            Wishlist.objects.create(user=self.user, mobile=self.mobile)

    def test_wishlist_str(self):
        item = Wishlist.objects.create(
            user=self.user,
            mobile=self.mobile
        )

        self.assertEqual(str(item), f"{self.user.username} - {self.mobile.name}")
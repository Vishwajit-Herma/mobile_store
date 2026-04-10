from apps.cart.models import Cart, CartItem
from apps.catalog.models import Brand, Mobile
from apps.accounts.models import Profile
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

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


class CartViewTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="user@test.com", username="testuser", password="password123"
        )

        complete_profile(self.user)

        self.client.login(email="user@test.com", password="password123")

        brand = Brand.objects.create(name="Samsung")

        self.mobile = Mobile.objects.create(
            brand=brand,
            name="Galaxy S23",
            price=70000,
            stock=5,
        )

    def test_add_to_cart_requires_login(self):

        self.client.logout()

        response = self.client.get(reverse("cart:add_to_cart", args=[self.mobile.id]))

        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.url)

    def test_add_new_item_to_cart(self):

        self.client.get(reverse("cart:add_to_cart", args=[self.mobile.id]))

        cart = Cart.objects.get(user=self.user)

        self.assertTrue(
            CartItem.objects.filter(cart=cart, mobile=self.mobile, quantity=1).exists()
        )

    def test_increase_quantity_if_item_exists(self):

        cart = Cart.objects.get(user=self.user)

        CartItem.objects.create(cart=cart, mobile=self.mobile, quantity=1)

        self.client.get(reverse("cart:add_to_cart", args=[self.mobile.id]))

        item = CartItem.objects.get(cart=cart, mobile=self.mobile)

        self.assertEqual(item.quantity, 2)

    def test_stock_limit_reached(self):

        cart = Cart.objects.get(user=self.user)

        CartItem.objects.create(
            cart=cart, mobile=self.mobile, quantity=self.mobile.stock
        )

        response = self.client.get(reverse("cart:add_to_cart", args=[self.mobile.id]))

        item = CartItem.objects.get(cart=cart, mobile=self.mobile)

        self.assertEqual(item.quantity, self.mobile.stock)
        self.assertEqual(response.status_code, 302)

    def test_mobile_out_of_stock(self):

        self.mobile.stock = 0
        self.mobile.save()

        response = self.client.get(reverse("cart:add_to_cart", args=[self.mobile.id]))

        self.assertEqual(response.status_code, 302)


class CartActionsTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="user@test.com", username="testuser", password="password123"
        )

        complete_profile(self.user)

        self.client.login(email="user@test.com", password="password123")

        brand = Brand.objects.create(name="Samsung")

        self.mobile = Mobile.objects.create(
            brand=brand,
            name="Galaxy S23",
            price=70000,
            stock=5,
        )

        self.cart = Cart.objects.get(user=self.user)

        self.item = CartItem.objects.create(
            cart=self.cart, mobile=self.mobile, quantity=2
        )

    def test_view_cart_page(self):

        response = self.client.get(reverse("cart:view_cart"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Galaxy S23")

    def test_view_cart_adjust_quantity_if_stock_reduced(self):
            
        self.mobile.stock = 1
        self.mobile.save()

        response = self.client.get(reverse("cart:view_cart"))

        self.item.refresh_from_db()
        self.assertEqual(self.item.quantity, 1)

    def test_view_cart_remove_if_out_of_stock(self):

        self.mobile.stock = 0
        self.mobile.save()

        self.client.get(reverse("cart:view_cart"))

        self.assertFalse(CartItem.objects.filter(id=self.item.id).exists())

    def test_increase_quantity(self):

        self.client.post(reverse("cart:increase", args=[self.item.id]))

        self.item.refresh_from_db()

        self.assertEqual(self.item.quantity, 3)

    def test_increase_quantity_stock_limit(self):

        self.item.quantity = self.mobile.stock
        self.item.save()

        self.client.post(reverse("cart:increase", args=[self.item.id]))

        self.item.refresh_from_db()

        self.assertEqual(self.item.quantity, self.mobile.stock)

    def test_increase_quantity_mobile_not_available(self):

        self.mobile.stock = 0
        self.mobile.save()

        self.item.mobile.refresh_from_db()

        response = self.client.post(reverse("cart:increase", args=[self.item.id]))

        self.item.refresh_from_db()

        self.assertEqual(self.item.quantity, 2)
        self.assertEqual(response.status_code, 302)

    def test_decrease_quantity(self):

        self.client.post(reverse("cart:decrease", args=[self.item.id]))

        self.item.refresh_from_db()

        self.assertEqual(self.item.quantity, 1)

    def test_decrease_quantity_remove_item(self):

        self.item.quantity = 1
        self.item.save()

        self.client.post(reverse("cart:decrease", args=[self.item.id]))

        self.assertFalse(CartItem.objects.filter(id=self.item.id).exists())

    def test_remove_item(self):

        self.client.post(reverse("cart:remove", args=[self.item.id]))

        self.assertFalse(CartItem.objects.filter(id=self.item.id).exists())

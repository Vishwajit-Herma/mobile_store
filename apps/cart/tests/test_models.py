from apps.cart.models import Cart, CartItem
from apps.catalog.models import Brand, Mobile
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

User = get_user_model()


class CartModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser", email="test@example.com", password="testpass"
        )

        self.cart = Cart.objects.get(user=self.user)

        brand = Brand.objects.create(name="Samsung")

        self.mobile = Mobile.objects.create(
            brand=brand,
            name="Galaxy S23",
            price=70000,
            stock=5,
        )

    def test_add_item_to_cart(self):
        item = CartItem.objects.create(cart=self.cart, mobile=self.mobile, quantity=2)
        self.assertEqual(self.cart.items.count(), 1) 
        self.assertEqual(item.quantity, 2)

    def test_cart_str(self):
        self.assertEqual(str(self.cart), f"Cart of {self.user.username}")

    def test_total_price(self):
        item = CartItem.objects.create(cart=self.cart, mobile=self.mobile, quantity=2)
        self.assertEqual(self.cart.total_price, item.quantity * self.mobile.price)

    def test_total_items(self):
        item = CartItem.objects.create(cart=self.cart, mobile=self.mobile, quantity=2)
        self.assertEqual(self.cart.total_items, item.quantity)


class CartItemModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser", email="test@example.com", password="testpass"
        )
        self.cart = Cart.objects.get(user=self.user)
        brand = Brand.objects.create(name="Samsung")
        self.mobile = Mobile.objects.create(
            brand=brand,
            name="Galaxy S23",
            price=70000,
            stock=5,
        )

    def test_cart_item_str(self):
        item = CartItem.objects.create(cart=self.cart, mobile=self.mobile, quantity=2)
        self.assertEqual(str(item), f"{self.mobile.name} ({item.quantity})")

    def test_cart_item_quantity_less_than_zero(self):
        items = CartItem.objects.create(cart=self.cart, mobile=self.mobile, quantity=0)

        with self.assertRaises(ValidationError):
            items.full_clean()

    def test_cart_item_quantity_greater_than_stock(self):
        items = CartItem.objects.create(
            cart=self.cart, mobile=self.mobile, quantity=self.mobile.stock + 1
        )
        with self.assertRaises(ValidationError):
            items.full_clean()

    def test_cart_item_subtotal(self):
        item = CartItem.objects.create(cart=self.cart, mobile=self.mobile, quantity=2)
        self.assertEqual(item.subtotal, item.quantity * item.mobile.price)

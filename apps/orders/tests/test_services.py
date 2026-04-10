from apps.cart.models import Cart, CartItem
from apps.catalog.models import Brand, Mobile
from apps.accounts.models import Profile
from apps.orders.models import Order, OrderItem, ReturnOrder
from apps.orders.services.order_service import OrderService
from apps.orders.services.return_order_service import ReturnService
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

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


class OrderServiceTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="user@test.com", username="testuser", password="password123"
        )
        complete_profile(self.user)
        brand = Brand.objects.create(name="Samsung")

        self.mobile = Mobile.objects.create(
            brand=brand, name="Galaxy S23", price=70000, stock=10
        )

        self.cart = Cart.objects.get(user=self.user)

        self.cart_item = CartItem.objects.create(
            cart=self.cart, mobile=self.mobile, quantity=2
        )

    def test_create_order_cod(self):
        order = OrderService.create_order(
            user=self.user,
            cart_items=CartItem.objects.filter(cart=self.cart),
            payment_method="COD",
        )

        self.assertEqual(order.payment_status, "PENDING")
        self.assertEqual(order.total_amount, 140000)

    def test_create_order_online_payment(self):

        order = OrderService.create_order(
            user=self.user,
            cart_items=CartItem.objects.filter(cart=self.cart),
            payment_method="CARD",
        )

        self.assertEqual(order.payment_status, "SUCCESS")

    def test_order_items_created(self):

        order = OrderService.create_order(
            user=self.user,
            cart_items=CartItem.objects.filter(cart=self.cart),
            payment_method="COD",
        )

        self.assertTrue(
            OrderItem.objects.filter(order=order, mobile=self.mobile).exists()
        )

    def test_stock_reduced_after_order(self):
        OrderService.create_order(
            user=self.user,
            cart_items=CartItem.objects.filter(cart=self.cart),
            payment_method="COD",
        )

        self.mobile.refresh_from_db()

        self.assertEqual(self.mobile.stock, 8)

    def test_cart_cleared_after_order(self):
        OrderService.create_order(
            user=self.user,
            cart_items=CartItem.objects.filter(cart=self.cart),
            payment_method="COD",
        )

        self.assertFalse(CartItem.objects.filter(cart=self.cart).exists())

    def test_insufficient_stock_raises_error(self):
        self.mobile.stock = 1
        self.mobile.save()

        with self.assertRaises(ValidationError):
            OrderService.create_order(
                user=self.user,
                cart_items=CartItem.objects.filter(cart=self.cart),
                payment_method="COD",
            )


class ReturnServiceTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="user@test.com", username="testuser", password="password123"
        )
        complete_profile(self.user)
        brand = Brand.objects.create(name="Samsung")

        self.mobile = Mobile.objects.create(
            brand=brand, name="Galaxy S23", price=70000, stock=5
        )

        self.order = Order.objects.create(
            user=self.user,
            status="DELIVERED",
            payment_method="CARD",
            payment_status="SUCCESS",
            total_amount=70000,
        )

        self.order_item = OrderItem.objects.create(
            order=self.order, mobile=self.mobile, quantity=1, price=70000
        )

    def test_create_return_success(self):

        return_request = ReturnService.create_return(
            order=self.order, reason="Defective"
        )

        self.assertIsInstance(return_request, ReturnOrder)
        self.assertEqual(return_request.order, self.order)

    def test_create_return_already_exists(self):

        ReturnOrder.objects.create(order=self.order, reason="Defective")

        with self.assertRaises(Exception):
            ReturnService.create_return(order=self.order, reason="Another reason")

    def test_create_return_not_delivered(self):

        self.order.status = "SHIPPED"
        self.order.save()

        with self.assertRaises(Exception):
            ReturnService.create_return(order=self.order, reason="Defective")

    def test_process_return_requires_approval(self):

        return_request = ReturnOrder.objects.create(
            order=self.order, reason="Defective", status="REQUESTED"
        )

        with self.assertRaises(Exception):
            ReturnService.process_return(return_request)

    def test_process_return_success(self):

        return_request = ReturnOrder.objects.create(
            order=self.order, reason="Defective", status="APPROVED"
        )

        old_stock = self.mobile.stock

        ReturnService.process_return(return_request)

        self.mobile.refresh_from_db()
        self.order.refresh_from_db()
        return_request.refresh_from_db()

        self.assertEqual(self.mobile.stock, old_stock + 1)
        self.assertEqual(self.order.status, "CANCELLED")
        self.assertEqual(return_request.status, "COMPLETED")

    def test_process_return_online_payment_refund(self):

        return_request = ReturnOrder.objects.create(
            order=self.order, reason="Defective", status="APPROVED"
        )

        ReturnService.process_return(return_request)

        self.order.refresh_from_db()

        self.assertEqual(self.order.payment_status, "SUCCESS")

    def test_process_return_cod_no_refund(self):

        self.order.payment_method = "COD"
        self.order.save()

        return_request = ReturnOrder.objects.create(
            order=self.order, reason="Defective", status="APPROVED"
        )

        ReturnService.process_return(return_request)

        self.order.refresh_from_db()

        self.assertEqual(self.order.payment_status, "SUCCESS")

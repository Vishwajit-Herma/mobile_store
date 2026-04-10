from unittest.mock import patch

from apps.cart.models import Cart, CartItem
from apps.catalog.models import Brand, Mobile
from apps.orders.models import Order, ReturnOrder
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


class PlaceOrderViewTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="user@test.com",
            username="testuser",
            password="password123",
        )

        complete_profile(self.user)

        self.client.login(email="user@test.com", password="password123")

        brand = Brand.objects.create(name="Samsung")

        self.mobile = Mobile.objects.create(
            brand=brand,
            name="Galaxy S23",
            price=70000,
            stock=10,
        )

        self.cart = Cart.objects.get(user=self.user)

        self.url = reverse("orders:place_order")
        
    def test_redirect_if_not_post(self):
        response = self.client.get(self.url)

        self.assertRedirects(response, reverse("cart:view_cart"))

    def test_empty_cart(self):
        response = self.client.post(self.url, {"payment_method": "COD"})

        self.assertRedirects(response, reverse("cart:view_cart"))

    @patch("apps.orders.services.order_service.OrderService.create_order")
    def test_successful_order(self, mock_create_order):
        CartItem.objects.create(cart=self.cart, mobile=self.mobile, quantity=1)

        order = Order.objects.create(user=self.user, total_amount=70000)
        mock_create_order.return_value = order

        response = self.client.post(self.url, {"payment_method": "COD"})

        self.assertRedirects(response, reverse("orders:order_detail", args=[order.id]))

        mock_create_order.assert_called_once()

    @patch("apps.orders.services.order_service.OrderService.create_order")
    def test_service_exception(self, mock_create_order):
        CartItem.objects.create(cart=self.cart, mobile=self.mobile, quantity=1)

        mock_create_order.side_effect = Exception("Stock unavailable")

        response = self.client.post(self.url, {"payment_method": "COD"})

        self.assertRedirects(response, reverse("cart:view_cart"))

    def test_login_required(self):
        self.client.logout()

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 302)


class OrderDetailViewTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="user@test.com", username="user", password="password123"
        )
        complete_profile(self.user)
        self.client.login(email="user@test.com", password="password123")

        self.order = Order.objects.create(user=self.user, total_amount=70000)

    def test_order_detail_view(self):

        response = self.client.get(reverse("orders:order_detail", args=[self.order.id]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "orders/order_detail.html")

    def test_order_detail_wrong_user(self):

        other = User.objects.create_user(
            email="other@test.com", username="other", password="password123"
        )

        order = Order.objects.create(user=other, total_amount=70000)

        response = self.client.get(reverse("orders:order_detail", args=[order.id]))

        self.assertEqual(response.status_code, 404)


class OrderHistoryViewTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="user@test.com", username="user", password="password123"
        )
        complete_profile(self.user)
        self.client.login(email="user@test.com", password="password123")

        self.order = Order.objects.create(user=self.user, total_amount=70000)

    def test_order_history_view(self):

        response = self.client.get(reverse("orders:order_history"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "orders/order_history.html")

        self.assertContains(response, self.order.id)


class RequestReturnViewTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="user@test.com", username="user", password="password123"
        )
        complete_profile(self.user)
        self.client.login(email="user@test.com", password="password123")

        self.order = Order.objects.create(user=self.user, total_amount=70000)

        self.url = reverse("orders:request_return", args=[self.order.id])

    def test_request_return_get(self):

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "orders/request_return.html")

    @patch("apps.orders.services.return_order_service.ReturnService.create_return")
    def test_request_return_success(self, mock_service):

        response = self.client.post(self.url, {"reason": "Defective item"})

        self.assertRedirects(
            response, reverse("orders:order_detail", args=[self.order.id])
        )

        mock_service.assert_called_once()

    @patch("apps.orders.services.return_order_service.ReturnService.create_return")
    def test_request_return_failure(self, mock_service):

        mock_service.side_effect = Exception("Return window expired")

        response = self.client.post(self.url, {"reason": "Defective item"})

        self.assertRedirects(
            response, reverse("orders:order_detail", args=[self.order.id])
        )


class ReturnOrderDetailTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="user@test.com", username="user", password="password123"
        )
        complete_profile(self.user)
        self.client.login(email="user@test.com", password="password123")

        self.order = Order.objects.create(user=self.user, total_amount=70000)

        self.return_order = ReturnOrder.objects.create(order=self.order)

    def test_return_order_detail(self):

        response = self.client.get(
            reverse("orders:return_order_detail", args=[self.return_order.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "orders/return_order_detail.html")

    def test_return_order_wrong_user(self):

        other = User.objects.create_user(
            email="other@test.com", username="other", password="password123"
        )

        order = Order.objects.create(user=other, total_amount=70000)
        return_order = ReturnOrder.objects.create(order=order)

        response = self.client.get(
            reverse("orders:return_order_detail", args=[return_order.id])
        )

        self.assertEqual(response.status_code, 404)


class ReturnOrderHistoryTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            email="user@test.com", username="user", password="password123"
        )
        complete_profile(self.user)
        self.client.login(email="user@test.com", password="password123")

        order = Order.objects.create(user=self.user, total_amount=70000)

        self.return_order = ReturnOrder.objects.create(order=order)

    def test_return_order_history(self):

        response = self.client.get(reverse("orders:return_order_history"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "orders/return_order_history.html")

        self.assertContains(response, self.return_order.id)

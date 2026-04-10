from apps.catalog.models import Brand, Mobile
from apps.orders.models import Order, OrderItem, ReturnOrder
from django.contrib.auth import get_user_model
from django.test import TestCase

User = get_user_model()


class OrderModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser", email="test@example.com", password="testpass"
        )
        self.mobile = Mobile.objects.create(
            name="Test Mobile",
            brand=Brand.objects.create(name="Test Brand"),
            price=50.00,
            stock=5,
        )

    def test_order_str(self):
        order = Order.objects.create(user=self.user, total_amount=100.00)
        self.assertEqual(str(order), f"Order #{order.id} - {order.user.username}")

    def test_order_item_get_total(self):
        order = Order.objects.create(user=self.user, total_amount=100.00)
        order_item = OrderItem.objects.create(
            order=order, mobile=self.mobile, quantity=2, price=50.00
        )
        self.assertEqual(order_item.get_total(), order_item.quantity * order_item.price)

    def test_return_order_str(self):
        return_order = ReturnOrder.objects.create(
            order=Order.objects.create(user=self.user, total_amount=100.00),
            reason="Test reason",
        )
        self.assertEqual(
            str(return_order),
            f"Return for Order #{return_order.order.id}",
        )

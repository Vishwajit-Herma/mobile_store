from unittest.mock import patch

from apps.orders.admin import ReturnOrderAdmin
from apps.orders.models import Order, ReturnOrder
from django.contrib.admin.sites import AdminSite
from django.contrib.auth import get_user_model
from django.test import TestCase

User = get_user_model()


class MockRequest:
    pass


class ReturnOrderAdminTests(TestCase):

    def setUp(self):

        self.admin_user = User.objects.create_superuser(
            email="admin@test.com", username="admin", password="password123"
        )

        self.site = AdminSite()
        self.admin = ReturnOrderAdmin(ReturnOrder, self.site)

        self.order = Order.objects.create(user=self.admin_user, total_amount=70000)

        self.return_order = ReturnOrder.objects.create(
            order=self.order, reason="Defective", status="REQUESTED"
        )

    @patch("apps.orders.services.return_order_service.ReturnService.process_return")
    def test_process_return_called_when_status_changes(self, mock_process):

        self.return_order.status = "APPROVED"

        form = None
        request = MockRequest()

        self.admin.save_model(request, self.return_order, form, change=True)

        mock_process.assert_called_once()

    @patch("apps.orders.services.return_order_service.ReturnService.process_return")
    def test_process_return_not_called_for_other_status(self, mock_process):

        self.return_order.status = "REQUESTED"

        form = None
        request = MockRequest()

        self.admin.save_model(request, self.return_order, form, change=True)

        mock_process.assert_not_called()

    @patch("apps.orders.services.return_order_service.ReturnService.process_return")
    def test_new_object_does_not_trigger_process(self, mock_process):

        new_order = Order.objects.create(user=self.admin_user, total_amount=70000)

        new_return = ReturnOrder(order=new_order, reason="Damaged", status="REQUESTED")

        request = MockRequest()

        self.admin.save_model(request, new_return, None, change=False)

        mock_process.assert_not_called()

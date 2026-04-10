import logging

from django.db import transaction
from ..models import ReturnOrder

logger = logging.getLogger("orders")
class ReturnService:

    @staticmethod
    @transaction.atomic
    def create_return(order, reason):

        if hasattr(order, "return_request"):
            raise Exception("Return already requested for this order.")

        if order.status != "DELIVERED":
            raise Exception("Only delivered orders can be returned.")

        return_request = ReturnOrder.objects.create(
            order=order,
            reason=reason,
        )

        return return_request

    @staticmethod
    @transaction.atomic
    def process_return(return_request):

        if return_request.status != "APPROVED":
            raise Exception("Return must be approved before processing.")

        order = return_request.order

        # Restore stock
        for item in order.items.select_related("mobile"):
            item.mobile.stock += item.quantity
            item.mobile.save()

        # Cancel order
        order.status = "CANCELLED"
        order.save()

        # Simulate refund (only for online payments)
        if order.payment_method != "COD":
            order.payment_status = "SUCCESS"
            order.save()

        # Mark return as completed
        return_request.status = "COMPLETED"
        return_request.save()
        
        logger.info(f"Return processed for order {order.id}")
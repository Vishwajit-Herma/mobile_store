from django.db import transaction
from django.core.exceptions import ValidationError
from ..models import Order, OrderItem


class OrderService:

    @staticmethod
    @transaction.atomic
    def create_order(user, cart_items, payment_method):

        total_amount = 0

        # Validate stock 
        for item in cart_items.select_related("mobile"):
            if item.mobile.stock < item.quantity:
                raise ValidationError(
                    f"{item.mobile.name} does not have enough stock."
                )
            total_amount += item.mobile.price * item.quantity

        # Create Order
        if payment_method == "COD":
            payment_status = "PENDING"
        else:
            payment_status = "SUCCESS"  

        order = Order.objects.create(
            user=user,
            total_amount=total_amount,
            payment_method=payment_method,
            payment_status=payment_status,
        )
        # Create Order Items
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                mobile=item.mobile,
                quantity=item.quantity,
                price=item.mobile.price,
            )

            # Reduce stock
            item.mobile.stock -= item.quantity
            item.mobile.save()

        # Clear cart
        cart_items.delete()

        return order
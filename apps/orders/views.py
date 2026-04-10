import logging

from django.shortcuts import redirect, get_object_or_404, render
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from apps.cart.models import CartItem
from .models import Order, ReturnOrder
from .services.order_service import OrderService
from .services.return_order_service import ReturnService

logger = logging.getLogger("orders")
    
@login_required
def place_order(request):
    """
    Handles placing an order for a user.
    """
    if request.method != "POST":
        return redirect("cart:view_cart")

    payment_method = request.POST.get("payment_method")

    cart_items = CartItem.objects.filter(cart__user=request.user)

    if not cart_items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect("cart:view_cart")

    try:
        order = OrderService.create_order(
            user=request.user,
            cart_items=cart_items,
            payment_method=payment_method,
        )
                    
        messages.success(request, f"Order #{order.id} placed successfully!")
        logger.info(f"Order placed successfully | order_id={order.id}")
        return redirect("orders:order_detail", order_id=order.id)

    except Exception as e:
        messages.error(request, str(e))
        logger.warning(f"Failed to place order | user_id={request.user.id} | error={e}")
        return redirect("cart:view_cart")


@login_required
def order_detail(request, order_id):
    """
    Displays the details of a specific order.
    """
    order = get_object_or_404(Order, id=order_id, user=request.user)

    return render(request, "orders/order_detail.html", {"order": order})


@login_required
def order_history(request):
    """
    Displays the order history for a user.
    """
    orders = (
        request.user.orders
        .prefetch_related("items__mobile")
        .order_by("-created_at")
    )
    return render(request, "orders/order_history.html", {
        "orders": orders,
    })
    
    
@login_required
def request_return(request, order_id):
    """
    Handles requesting a return for an order.
    """
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if request.method == "POST":
        reason = request.POST.get("reason")

        try:
            ReturnService.create_return(order, reason)
            messages.success(request, "Return request submitted.")
            logger.info(f"Return request submitted | order_id={order.id}")
        except Exception as e:
            messages.error(request, str(e))
            logger.warning(f"Failed to submit return request | order_id={order.id} | error={e}")
            
        return redirect("orders:order_detail", order_id=order.id)

    return render(request, "orders/request_return.html", {"order": order})


@login_required
def return_order_detail(request, return_order_id):
    """
    Displays the details of a specific return order.
    """
    return_order = get_object_or_404(ReturnOrder, id=return_order_id, order__user=request.user)
    return render(request, "orders/return_order_detail.html", {"return_order": return_order})


@login_required
def return_order_history(request):
    """
    Displays the return order history for a user.
    """
    return_orders = ReturnOrder.objects.filter(order__user=request.user).select_related("order").order_by("-created_at")
    return render(request, "orders/return_order_history.html", {
        "return_orders": return_orders,
    })
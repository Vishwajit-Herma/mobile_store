import logging

from apps.catalog.models import Mobile
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST


from .models import Cart, CartItem

logger = logging.getLogger("cart")


@login_required
def add_to_cart(request, mobile_id):
    """
    Adds a mobile to the user's cart.
    """
    mobile = get_object_or_404(Mobile, id=mobile_id)

    cart, _ = Cart.objects.get_or_create(user=request.user)

    try:
        cart_item = CartItem.objects.get(cart=cart, mobile=mobile)

        # If item already exists -> increase quantity safely
        if cart_item.quantity >= mobile.stock:
            messages.error(request, "Stock limit reached.")
            return redirect("cart:view_cart")

        cart_item.quantity += 1
        cart_item.save()

    except CartItem.DoesNotExist:
        # Fresh add -> always start from 1
        if mobile.stock < 1:
            messages.error(request, "Item is out of stock.")
            return redirect("catalog:mobile_detail", slug=mobile.slug)

        CartItem.objects.create(cart=cart, mobile=mobile, quantity=1)

    messages.success(request, "Item added to cart.")
    logger.info(f"{request.user.username} added {mobile.name} to cart")
    return redirect("cart:view_cart")


@login_required
def view_cart(request):
    """
    Displays the user's shopping cart.
    """   
    cart = (
        Cart.objects.select_related("user")
        .prefetch_related("items__mobile")
        .get(user=request.user)
    )

    # stock revalidation
    for item in cart.items.all():
        if item.quantity > item.mobile.stock:
            if item.mobile.stock == 0:
                item.delete()
                messages.warning(request, f"{item.mobile.name} removed (out of stock-Please refresh the page).")
            else:
                item.quantity = item.mobile.stock
                item.save()
                messages.warning(
                    request, f"{item.mobile.name} quantity adjusted to available stock (Please Refresh the page)."
                )
    return render(request, "cart/cart_detail.html", {"cart": cart})


@require_POST
@login_required
def increase_quantity(request, item_id):
    """
    Increases the quantity of a cart item.
    """
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)

    if not item.mobile.is_available:
        messages.error(request, "Item is no longer available.")
        return redirect("cart:view_cart")

    if item.quantity >= item.mobile.stock:
        messages.error(request, "Stock limit reached.")
    else:
        item.quantity += 1
        item.save()
        messages.success(request, "Quantity increased.")
        logger.info(f"{request.user.username} increased quantity of {item.mobile.name}")

    return redirect("cart:view_cart")


@login_required
@require_POST
def decrease_quantity(request, item_id):
    """
    Decreases the quantity of a cart item.
    """
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)

    if item.quantity > 1:
        item.quantity -= 1
        item.save()
        messages.success(request, "Quantity decreased.")
    else:
        item.delete()
        messages.success(request, "Item removed from cart.")
        logger.info(f"{request.user.username} decreased quantity of {item.mobile.name}")

    return redirect("cart:view_cart")


@require_POST
@login_required
def remove_item(request, item_id):
    """
    Removes an item from the user's cart.
    """
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.delete()
    messages.success(request, "Item removed from cart.")
    logger.info(f"{request.user.username} removed {item.mobile.name} from cart")
    return redirect("cart:view_cart")

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from ..models import Mobile, Wishlist


@login_required
def add_to_wishlist(request, mobile_id):
    """
    Adds a mobile to the user's wishlist.
    """
    mobile = get_object_or_404(Mobile, id=mobile_id)

    obj, created = Wishlist.objects.get_or_create(
        user=request.user,
        mobile=mobile
    )

    if created:
        messages.success(request, "Added to wishlist.")
    else:
        messages.error(request, "Already in wishlist.")

    return redirect("catalog:mobile_detail", slug=mobile.slug)


@login_required
def remove_from_wishlist(request, mobile_id):
    """
    Removes a mobile from the user's wishlist.
    """
    Wishlist.objects.filter(
        user=request.user,
        mobile_id=mobile_id
    ).delete()

    messages.success(request, "Removed from wishlist.")
    return redirect("catalog:wishlist")


@login_required
def wishlist_view(request):
    """
    Renders the user's wishlist view.
    """
    wishlist_items = (
        request.user.wishlist_items
        .select_related("mobile", "mobile__brand")
    )

    return render(request, "catalog/wishlist.html", {
        "wishlist_items": wishlist_items
    })
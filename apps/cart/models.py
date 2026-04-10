"""
Models for managing shopping cart functionality.
"""
from django.db import models
from django.conf import settings
from apps.catalog.models import Mobile
from django.core.exceptions import ValidationError

class Cart(models.Model):
    """
    Represents a user's shopping cart.
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cart"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def total_price(self):
        return sum(item.subtotal for item in self.items.all())

    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())

    def __str__(self):
        return f"Cart of {self.user.username}"


class CartItem(models.Model):
    """
    Represents an item in a user's shopping cart.
    """
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")

    mobile = models.ForeignKey(Mobile, on_delete=models.CASCADE)

    quantity = models.PositiveIntegerField(default=1)
    
    def clean(self):
        if self.quantity <= 0:
            raise ValidationError("Quantity must be greater than zero.")

        if self.quantity > self.mobile.stock:
            raise ValidationError("Quantity exceeds available stock.")

    class Meta:
        unique_together = ("cart", "mobile")
        ordering = ["id"]

    @property
    def subtotal(self):
        return self.mobile.price * self.quantity

    def __str__(self):
        return f"{self.mobile.name} ({self.quantity})"

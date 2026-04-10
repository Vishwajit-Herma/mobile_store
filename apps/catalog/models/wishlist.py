from django.conf import settings
from django.db import models
from .mobile import Mobile

class Wishlist(models.Model):
    """
    Represents a wishlist item for a user.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="wishlist_items"
    )
    mobile = models.ForeignKey(
        Mobile,
        on_delete=models.CASCADE,
        related_name="wishlisted_by"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "mobile")

    def __str__(self):
        return f"{self.user.username} - {self.mobile.name}"
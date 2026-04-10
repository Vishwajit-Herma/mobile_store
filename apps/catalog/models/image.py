from django.core.exceptions import ValidationError
from django.db import models

from .mobile import Mobile


class MobileImage(models.Model):
    """
    Represents an image for a mobile device.
    """
    mobile = models.ForeignKey(Mobile, on_delete=models.CASCADE, related_name="images")

    image = models.ImageField(upload_to="mobiles/images/")

    alt_text = models.CharField(
        max_length=255, blank=True, help_text="Alternative text"
    )

    is_primary = models.BooleanField(
        default=False, help_text="Main image shown in listing page"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    # handles only one primary image
    def clean(self):
        if self.is_primary:
            existing_primary = MobileImage.objects.filter(
                mobile=self.mobile, is_primary=True
            ).exclude(pk=self.pk)

            if existing_primary.exists():
                raise ValidationError("Only one primary image allowed per mobile.")

    class Meta:
        ordering = ["-is_primary", "id"]
        indexes = [
            models.Index(fields=["mobile", "is_primary"]),
        ]

    def __str__(self):
        return f"Image of {self.mobile.name}"

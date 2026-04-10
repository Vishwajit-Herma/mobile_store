import logging

from django.core.exceptions import ValidationError
from django.db import models
from django.utils.text import slugify

from ..managers import AvailableMobileManager
from .brand import Brand

logger = logging.getLogger("catalog")


class Mobile(models.Model):
    """
    Represents a mobile device in the catalog.
    """

    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name="mobiles")
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True, null=True)

    is_available = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = models.Manager()  # default manager
    available = AvailableMobileManager()  # custom manager

    def clean(self):
        if self.price <= 0:
            raise ValidationError("Price must be greater than 0.")

        if self.stock < 0:
            raise ValidationError("Stock cannot be negative.")

    @property
    def primary_image(self):
        return self.images.filter(is_primary=True).first()

    class Meta:
        ordering = ["-created_at"]
        unique_together = ("brand", "name")
        indexes = [
            models.Index(fields=["price"]),
            models.Index(fields=["is_available"]),
            models.Index(fields=["brand"]),
        ]

    # add slug automatically
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.brand.name}-{self.name}")
            slug = base_slug
            counter = 1

            while Mobile.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug

        # Auto availability logic
        self.is_available = self.stock > 0
        logger.info(f"Mobile saved: {self.name} | Stock: {self.stock}")

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.brand.name} {self.name}"

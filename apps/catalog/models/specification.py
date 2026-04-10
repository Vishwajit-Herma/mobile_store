from django.core.exceptions import ValidationError
from django.db import models

from .mobile import Mobile


class RAM(models.Model):
    """
    Represents a RAM size for a mobile device.
    """

    size = models.PositiveIntegerField(
        unique=True, help_text="RAM size in GB", db_index=True
    )

    class Meta:
        ordering = ["size"]
        verbose_name = "RAM"
        verbose_name_plural = "RAM"

    def __str__(self):
        return f"{self.size} GB"


class Storage(models.Model):
    """
    Represents a storage size for a mobile device.
    """

    size = models.PositiveIntegerField(
        unique=True, help_text="Storage size in GB", db_index=True
    )

    class Meta:
        ordering = ["size"]

    def __str__(self):
        return f"{self.size} GB"


class Processor(models.Model):
    """
    Represents a processor in a mobile device.
    """

    name = models.CharField(max_length=150, unique=True)
    manufacturer = models.CharField(max_length=100)
    generation = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        ordering = ["manufacturer", "name"]
        indexes = [
            models.Index(fields=["manufacturer"]),
            models.Index(fields=["name"]),
        ]

    def __str__(self):
        return self.name


class MobileSpecification(models.Model):
    """
    Represents the specifications of a mobile device.
    """

    mobile = models.OneToOneField(
        Mobile, on_delete=models.CASCADE, related_name="specification"
    )

    ram = models.ForeignKey("RAM", on_delete=models.PROTECT)
    storage = models.ForeignKey("Storage", on_delete=models.PROTECT)
    processor = models.ForeignKey("Processor", on_delete=models.PROTECT)

    battery_capacity = models.PositiveIntegerField()
    display_size = models.DecimalField(max_digits=4, decimal_places=2)

    front_camera_mp = models.PositiveIntegerField(null=True, blank=True)
    back_camera_mp = models.PositiveIntegerField(null=True, blank=True)

    weight_grams = models.PositiveIntegerField(null=True, blank=True)

    launched_year = models.PositiveIntegerField(null=True, blank=True)
    refresh_rate = models.PositiveIntegerField(
        help_text="Refresh rate in Hz", blank=True, null=True
    )

    def clean(self):
        if self.display_size <= 0:
            raise ValidationError("Display size must be positive.")

        if self.battery_capacity <= 0:
            raise ValidationError("Battery capacity must be positive.")

        if self.front_camera_mp <= 0:
            raise ValidationError("Front camera MP must be positive.")

        if self.back_camera_mp and self.back_camera_mp <= 0:
            raise ValidationError("Back camera MP must be positive.")

        if self.refresh_rate and self.refresh_rate <= 0:
            raise ValidationError("Refresh rate must be positive.")

    class Meta:
        indexes = [
            models.Index(fields=["battery_capacity"]),
        ]

    def __str__(self):
        return f"Specifications of {self.mobile}"

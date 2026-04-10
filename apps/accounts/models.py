"""
Accounts application models.

This module defines:
- Custom User model with role-based system.
- Profile model for storing customer-specific details.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.urls import reverse

from .managers import UserManager

# Validators
phone_validator = RegexValidator(
    regex=r"^[6-9]\d{9}$", message="Enter a valid 10-digit Indian mobile number."
)

postal_code_validator = RegexValidator(
    regex=r"^\d{6}$", message="Enter a valid 6-digit postal code."
)


class User(AbstractUser):
    """
    Custom User model using email as the authentication field.

    Roles:
    - ADMIN: System administrator
    - CUSTOMER: Regular store customer
    """

    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        CUSTOMER = "CUSTOMER", "Customer"

    email = models.EmailField(unique=True, db_index=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CUSTOMER)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    objects = UserManager()

    def clean(self):
        """
        Custom permissions used for role-based access control.
        """

        super().clean()

        if self.email:
            self.email = self.email.lower()

        if not self.username:
            raise ValidationError("Username is required")

    def save(self, *args, **kwargs):
        """
        Override save method to ensure clean validation before saving.
        """

        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN

    @property
    def is_customer(self):
        return self.role == self.Role.CUSTOMER

    def __str__(self):
        return f"{self.username} ({self.role})"


class Profile(models.Model):
    """
    Profile model storing additional customer details.

    One-to-one relationship with User.
    """

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")

    full_name = models.CharField(max_length=255, blank=True)
    phone_number = models.CharField(
        max_length=15, blank=True, validators=[phone_validator]
    )
    address_line_1 = models.CharField(max_length=255, blank=True)
    address_line_2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(
        max_length=20, blank=True, validators=[postal_code_validator]
    )

    is_profile_completed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["city"]),
            models.Index(fields=["state"]),
            models.Index(fields=["full_name"]),
        ]

    def get_absolute_url(self):
        return reverse("profile_detail")

    def clean(self):
        """
        Enforce profile completion validation for customers only.
        """

        super().clean()

        if self.user.role == User.Role.ADMIN:
            return

        if self.is_profile_completed:
            if not self.full_name:
                raise ValidationError("Full name is required to complete profile.")

            if not self.phone_number:
                raise ValidationError("Phone number is required to complete profile.")

            if not self.postal_code:
                raise ValidationError("Postal code is required to complete profile.")

            if not self.city:
                raise ValidationError("City is required to complete profile.")

            if not self.state:
                raise ValidationError("State is required to complete profile.")

            if not self.address_line_1:
                raise ValidationError("Address line 1 is required to complete profile.")

    def save(self, *args, **kwargs):
        """
        Override save method to ensure clean validation before saving.
        """
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Profile of {self.user.username}"

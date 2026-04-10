"""
Signals for accounts app.

Responsible for:
- Auto-creating user profile
- Assigning user groups
"""

from django.db.models.signals import post_save, post_migrate
from django.contrib.auth.models import Group, Permission
from django.dispatch import receiver
from .models import User, Profile
        

@receiver(post_migrate)
def create_user_groups(sender, **kwargs):
    """
    Creates default user groups.
    """
    Group.objects.get_or_create(name="Admin")
    Group.objects.get_or_create(name="Customer")


@receiver(post_save, sender=User)
def assign_user_role(sender, instance, created, **kwargs):
    """
    Assigns group and privileges based on user role.
    """
    if not created:
        return

    if instance.role == User.Role.ADMIN:
        group = Group.objects.get(name="Admin")
        instance.groups.add(group)

        # Give full admin privileges
        if not instance.is_staff or not instance.is_superuser:
            instance.is_staff = True
            instance.is_superuser = True
            instance.save(update_fields=["is_staff", "is_superuser"])

    elif instance.role == User.Role.CUSTOMER:
        group = Group.objects.get(name="Customer")
        instance.groups.add(group)
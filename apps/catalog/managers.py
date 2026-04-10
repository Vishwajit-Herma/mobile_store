from django.db import models


class AvailableMobileManager(models.Manager):
    """
    Manager for filtering available mobiles.
    """
    def get_queryset(self):
        return super().get_queryset().filter(is_available=True)
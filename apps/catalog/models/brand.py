from django.db import models
from django.forms import ValidationError
from django.utils.text import slugify


class Brand(models.Model):
    """
    Represents a mobile brand.
    """
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    logo = models.ImageField(upload_to="brands/logos/", blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["slug"]),
            models.Index(fields=["is_active"]),
        ]

    # add slug automatically
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1

            while Brand.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug

        super().save(*args, **kwargs)
        
    def delete(self, *args, **kwargs):
        if self.mobiles.exists():
            raise ValidationError("Cannot delete brand with existing mobiles.")
        super().delete(*args, **kwargs)

    def __str__(self):
        return self.name

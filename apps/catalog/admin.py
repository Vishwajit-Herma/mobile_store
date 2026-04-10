from decimal import Decimal

from django.contrib import admin
from django.utils.html import format_html

from .models import (RAM, Brand, Mobile, MobileImage, MobileSpecification,
                     Processor, Storage)


class MobileInline(admin.TabularInline):
    model = Mobile
    extra = 1


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    """
    Admin interface for managing brands.
    """
    list_display = ("name", "mobile_count", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}
    inlines = [MobileInline]

    def mobile_count(self, obj):
        return obj.mobiles.count()


@admin.register(RAM)
class RAMAdmin(admin.ModelAdmin):
    """
    Admin interface for managing RAM sizes.
    """

    list_display = ("size",)
    ordering = ("size",)


@admin.register(Storage)
class StorageAdmin(admin.ModelAdmin):
    """
    Admin interface for managing storage sizes.
    """

    list_display = ("size",)
    ordering = ("size",)


@admin.register(Processor)
class ProcessorAdmin(admin.ModelAdmin):
    """
    Admin interface for managing processors.
    """

    list_display = ("name", "manufacturer", "generation")
    list_filter = ("manufacturer",)
    search_fields = ("name",)


class MobileImageInline(admin.TabularInline):
    """
    Inline admin for managing mobile images.
    """

    model = MobileImage
    extra = 1


class MobileSpecificationInline(admin.StackedInline):
    model = MobileSpecification


@admin.register(Mobile)
class MobileAdmin(admin.ModelAdmin):
    """
    Admin interface for managing mobiles.
    """
    list_per_page = 20
    list_display = ("name", "brand", "price", "stock","stock_status", "is_available")
    list_editable = ("price", "stock", "is_available")
    list_filter = ("brand", "is_available")
    search_fields = ("name",)
    actions = ["increase_price_10_percent", "decrease_price_10_percent"]
    prepopulated_fields = {"slug": ("name",)}
    list_select_related = ("brand",)
    inlines = [MobileImageInline, MobileSpecificationInline]

    # Action -> Increase Price by 10%
    def increase_price_10_percent(self, request, queryset):
        for mobile in queryset:
            mobile.price = mobile.price * Decimal("1.10")
            mobile.save()

        self.message_user(request, "Price increased by 10%.")

    increase_price_10_percent.short_description = "Increase price by 10%%"
    
    # Action -> Decrease Price by 10%
    def decrease_price_10_percent(self, request, queryset):
        for mobile in queryset:
            mobile.price = mobile.price * Decimal("0.90")
            mobile.save()

        self.message_user(request, "Price decreased by 10%.")

    decrease_price_10_percent.short_description = "Decrease price by 10%%"

    # Field -> Stock Alerts
    def stock_status(self, obj):
        if obj.stock <= 0:
            return format_html('<span style="color:{};">{}</span>', "red", "Out of Stock")
        elif obj.stock < 5:
            return format_html('<span style="color:{};">{}</span>', "orange", "Low Stock")
        return format_html('<span style="color:{};">{}</span>', "green", "In Stock")
    stock_status.short_description = "Stock Status"


@admin.register(MobileSpecification)
class MobileSpecificationAdmin(admin.ModelAdmin):
    """
    Admin interface for managing mobile specifications.
    """

    list_display = (
        "mobile",
        "ram",
        "storage",
        "processor",
        "battery_capacity",
        "display_size",
    )
    list_select_related = (
        "mobile",
        "ram",
        "storage",
        "processor",
    )

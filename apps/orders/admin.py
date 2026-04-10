from django.contrib import admin
from .models import Order, OrderItem, ReturnOrder
from .services.return_order_service import ReturnService
# Register your models here.

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """
    Admin configuration for Order model.
    """

    list_display = ("user", "id", "total_amount", "status", "created_at")
    list_filter = ("status", "created_at")

    inlines = [OrderItemInline]
    

@admin.register(ReturnOrder)
class ReturnOrderAdmin(admin.ModelAdmin):
    """
    Admin configuration for ReturnOrder model.
    """

    list_display = ("order", "status", "created_at")
    list_filter = ("status",)
    

    def save_model(self, request, obj, form, change):
        """
        Called when admin saves a ReturnOrder.
        """

        # Check if status changed to APPROVED
        if change:
            old_obj = ReturnOrder.objects.get(pk=obj.pk)

            if (
                old_obj.status == "REQUESTED"
                and obj.status == "APPROVED"
            ):
                super().save_model(request, obj, form, change)
                ReturnService.process_return(obj)
                return

        super().save_model(request, obj, form, change)
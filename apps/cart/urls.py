from django.urls import path
from . import views

app_name = "cart"

urlpatterns = [
    path("", views.view_cart, name="view_cart"),
    path("add/<int:mobile_id>/", views.add_to_cart, name="add_to_cart"),
    path("increase/<int:item_id>/", views.increase_quantity, name="increase"),
    path("decrease/<int:item_id>/", views.decrease_quantity, name="decrease"),
    path("remove/<int:item_id>/", views.remove_item, name="remove"),
]
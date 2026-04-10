from django.urls import path
from . import views

app_name = "orders"

urlpatterns = [
    path("place/", views.place_order, name="place_order"),
    path("history/", views.order_history, name="order_history"),
    path("<int:order_id>/", views.order_detail, name="order_detail"),
    path("<int:order_id>/return/", views.request_return, name="request_return"),
    path(
        "return/<int:return_order_id>/detail/",
        views.return_order_detail,
        name="return_order_detail",
    ),
    path("return/history/", views.return_order_history, name="return_order_history"),
]

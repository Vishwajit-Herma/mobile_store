from django.urls import path
from .views.mobile_list import MobileListView
from .views.mobile_detail import MobileDetailView
from .views.compare import clear_compare, compare_mobiles, add_single_to_compare, remove_from_compare
from .views.wishlist import wishlist_view, add_to_wishlist, remove_from_wishlist

app_name = "catalog"

urlpatterns = [
    path("", MobileListView.as_view(), name="mobile_list"),
    path("mobile/<slug:slug>/", MobileDetailView.as_view(), name="mobile_detail"),
    path("compare/", compare_mobiles, name="compare"),
    path("compare/add/<int:mobile_id>/", add_single_to_compare, name="add_single_to_compare"),
    path("compare/remove/<int:mobile_id>/", remove_from_compare, name="remove_from_compare"),
    path("compare/clear/", clear_compare, name="clear_compare"),

    path("wishlist/", wishlist_view, name="wishlist"),
    path("wishlist/add/<int:mobile_id>/", add_to_wishlist, name="add_to_wishlist"),
    path("wishlist/remove/<int:mobile_id>/", remove_from_wishlist, name="remove_from_wishlist"),
]

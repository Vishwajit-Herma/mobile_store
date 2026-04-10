from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import DetailView

from ..models import Mobile


class MobileDetailView(LoginRequiredMixin, DetailView):
    """
    Displays the details of a specific mobile device.
    """

    model = Mobile
    template_name = "catalog/mobile_detail.html"
    context_object_name = "mobile"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Mobile.available.select_related(
            "brand",
            "specification__ram",
            "specification__storage",
            "specification__processor",
        ).prefetch_related("images")

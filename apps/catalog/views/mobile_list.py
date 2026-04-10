from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView
from django.db.models import Q

from ..models import Brand, Mobile


class MobileListView(LoginRequiredMixin, ListView):
    """
    Displays a list of available mobile devices.
    """

    model = Mobile
    template_name = "catalog/mobile_list.html"
    context_object_name = "mobiles"
    paginate_by = 10

    def get_queryset(self):
        queryset = Mobile.available.select_related(
            "brand",
            "specification__ram",
            "specification__storage",
            "specification__processor",
        ).prefetch_related("images")

        # Search
        search_query = self.request.GET.get("q")
        if search_query:
            queryset = queryset.filter(
                Q(name__icontains=search_query)
                | Q(brand__name__icontains=search_query)
            )

        # Brand filter
        brand_slug = self.request.GET.get("brand")
        if brand_slug:
            queryset = queryset.filter(brand__slug=brand_slug)

        # Sorting
        sort = self.request.GET.get("sort")
        if sort == "price_low":
            queryset = queryset.order_by("price")
        elif sort == "price_high":
            queryset = queryset.order_by("-price")

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        querydict = self.request.GET.copy()
        querydict.pop("page", None)
        context["querystring"] = querydict.urlencode()
        context["compare_list"] = self.request.session.get("compare_list", [])

        context["brands"] = Brand.objects.filter(is_active=True)
        return context

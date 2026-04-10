from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from ..models import Mobile


@login_required
def add_single_to_compare(request, mobile_id):
    """
    Adds a single mobile to the compare list.
    """
    compare_list = request.session.get("compare_list", [])
    mobile_id = str(mobile_id)

    if mobile_id not in compare_list:
        if len(compare_list) >= 4:
            messages.error(request, "Maximum 4 mobiles allowed.")
            next_url = request.GET.get("next")
            return redirect(next_url or "catalog:mobile_list")
        compare_list.append(mobile_id)

    request.session["compare_list"] = compare_list
    request.session.modified = True

    next_url = request.GET.get("next")
    return redirect(next_url or "catalog:mobile_list")

@login_required
def compare_mobiles(request):
    """
    Compares multiple mobile devices.
    """
    mobile_ids = request.session.get("compare_list", [])

    mobiles = (
        Mobile.available.filter(id__in=mobile_ids)
        .select_related(
            "brand",
            "specification__ram",
            "specification__storage",
            "specification__processor",
        )
        .prefetch_related("images")
    )
    if mobiles.count() < 2:
        messages.error(request, "Select at least two mobiles to compare.")
        return redirect("catalog:mobile_list")

    max_ram = max(mobile.specification.ram.size for mobile in mobiles)
    max_storage = max(mobile.specification.storage.size for mobile in mobiles)
    min_price = min(mobile.price for mobile in mobiles)
    max_battery = max(mobile.specification.battery_capacity for mobile in mobiles)
    max_front_camera = max(mobile.specification.front_camera_mp for mobile in mobiles)
    max_back_camera = max(mobile.specification.back_camera_mp for mobile in mobiles)
    min_display = min(mobile.specification.display_size for mobile in mobiles)

    PROCESSOR_RANK = {
        "Snapdragon 8 Gen 3": 5,
        "Snapdragon 8 Gen 2": 4,
        "Apple A17": 5,
        "Apple A16": 4,
        "Dimensity 9200": 4,
    }

    max_processor_score = max(
        PROCESSOR_RANK.get(m.specification.processor.name, 0) for m in mobiles
    )

    return render(
        request,
        "catalog/compare.html",
        {
            "mobiles": mobiles,
            "compare_list": mobile_ids,
            "max_ram": max_ram,
            "max_storage": max_storage,
            "min_price": min_price,
            "max_battery": max_battery,
            "max_back_camera": max_back_camera,
            "max_front_camera": max_front_camera,
            "min_display": min_display,
            "max_processor_score": max_processor_score,
            "processor_rank": PROCESSOR_RANK,
        },
    )


@login_required
def remove_from_compare(request, mobile_id):
    """
    Removes a mobile from the compare list.
    """
    compare_list = request.session.get("compare_list", [])
    mobile_id = str(mobile_id)

    if mobile_id in compare_list:
        compare_list.remove(mobile_id)

    request.session["compare_list"] = compare_list
    request.session.modified = True

    return redirect("catalog:compare")


@login_required
def clear_compare(request):
    """Clears the compare list."""
    request.session["compare_list"] = []
    request.session.modified = True
    messages.success(request, "Compare list cleared.")
    return redirect("catalog:mobile_list")

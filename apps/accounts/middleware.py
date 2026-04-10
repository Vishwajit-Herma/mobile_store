import logging

from django.shortcuts import redirect
from django.urls import reverse
from apps.accounts.models import Profile
from django.contrib import messages

logger = logging.getLogger("accounts")


class ProfileCompletionMiddleware:
    """
    Middleware to enforce profile completion for authenticated users.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        # Skip anonymous users
        if not request.user.is_authenticated:
            return self.get_response(request)

        # Skip superusers
        if request.user.is_superuser:
            return self.get_response(request)

        # Allow admin panel access
        if request.path.startswith("/admin/"):
            return self.get_response(request)

        # Ensure profile exists
        profile, _ = Profile.objects.get_or_create(user=request.user)

        allowed_paths = [
            reverse("profile_edit"),
            reverse("logout"),
        ]

        # If profile incomplete
        if not profile.is_profile_completed:
            if request.path not in allowed_paths:

                logger.warning(
                    f"Blocked access due to incomplete profile | "
                    f"email={request.user.email} | path={request.path}"
                )
                messages.warning(request, "Please complete your profile before accessing this page.")

                return redirect("profile_edit")

        return self.get_response(request)
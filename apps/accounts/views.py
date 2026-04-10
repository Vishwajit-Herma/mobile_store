"""
Accounts views.

Handles:
- User registration
- Email-based login
- Logout
- Profile view & update
"""

import logging

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, UpdateView

from .forms import EmailAuthenticationForm, ProfileUpdateForm, SignUpForm
from .models import Profile

logger = logging.getLogger("accounts")
User = get_user_model()


class SignUpView(CreateView):
    """
    Handles user registration.
    """

    form_class = SignUpForm
    template_name = "accounts/signup.html"
    success_url = reverse_lazy("login")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("catalog:mobile_list")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)
        Profile.objects.create(user=self.object)

        messages.success(self.request, "Account created successfully. Please login.")
        logger.info(f"User registered successfully | email={self.object.email}")
        return response

    def form_invalid(self, form):
        messages.error(self.request, "Please correct the errors below.")
        logger.warning("Signup failed due to invalid data")
        return super().form_invalid(form)


class CustomLoginView(LoginView):
    """
    Custom login view with email-based authentication.
    """

    template_name = "accounts/login.html"
    authentication_form = EmailAuthenticationForm
    redirect_authenticated_user = True

    def get_success_url(self):
        next_url = self.request.POST.get("next") or self.request.GET.get("next")

        if next_url:
            return next_url

        return reverse_lazy("catalog:mobile_list")

    def form_valid(self, form):
        user = form.get_user()
        messages.success(self.request, "Login successful.")

        logger.info(f"Login successful | email={user.email}")
        return super().form_valid(form)

    def form_invalid(self, form):
        logger.warning("Login failed | invalid credentials")
        messages.error(self.request, "Invalid email or password.")
        return super().form_invalid(form)


class CustomLogoutView(LogoutView):
    """
    Custom logout view.
    """

    next_page = reverse_lazy("login")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.info(request, "You have been logged out.")
            logger.info(f"User logged out | email={request.user.email}")
        return super().dispatch(request, *args, **kwargs)


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    """
    Handles profile update for authenticated users.
    """

    model = Profile
    form_class = ProfileUpdateForm
    template_name = "accounts/profile_edit.html"
    success_url = reverse_lazy("catalog:mobile_list")

    def get_object(self):
        return self.request.user.profile

    def form_valid(self, form):
        profile = form.save(commit=False)
        profile.is_profile_completed = True
        profile.save()
        messages.success(self.request, "Profile updated successfully.")
        logger.info(f"Profile updated | email={self.request.user.email}")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Please fix the errors below.")
        logger.warning(f"Profile update failed | email={self.request.user.email}")
        return super().form_invalid(form)


class ProfileDetailView(LoginRequiredMixin, DetailView):
    """
    Displays profile details for authenticated users.
    """

    template_name = "accounts/profile_detail.html"
    context_object_name = "profile"

    def get_object(self):
        profile = self.request.user.profile
        logger.info(f"Profile viewed | email={self.request.user.email}")
        return profile



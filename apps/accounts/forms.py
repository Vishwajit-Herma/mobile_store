"""
Accounts forms.

Contains:
- Email-based authentication form
- User registration form
- Profile update form
"""

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import authenticate, get_user_model
from django.core.exceptions import ValidationError

from .models import Profile

User = get_user_model()


class EmailAuthenticationForm(AuthenticationForm):
    """
    Custom authentication form using email instead of username.
    """

    username = forms.EmailField(label="Email")

    def clean(self):
        email = self.cleaned_data.get("username")
        password = self.cleaned_data.get("password")

        if email:
            email = email.lower()

        if email and password:
            self.user_cache = authenticate(self.request, email=email, password=password)

            if self.user_cache is None:
                raise ValidationError("Invalid email or password.")

            if not self.user_cache.is_active:
                raise ValidationError("This account is inactive.")

        return self.cleaned_data


class SignUpForm(UserCreationForm):
    """
    Custom user creation form.
    """

    class Meta:
        model = User
        fields = ("email", "username", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data.get("email").lower()

        if User.objects.filter(email=email).exists():
            raise ValidationError("This email is already registered.")

        return email

    def clean_username(self):
        username = self.cleaned_data.get("username")

        if len(username) < 4:
            raise ValidationError("Username must be at least 4 characters long.")

        if not username.isalnum():
            raise ValidationError("Username must contain only letters and numbers.")

        return username

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            raise ValidationError("Passwords do not match.")

        return password2


class ProfileUpdateForm(forms.ModelForm):
    """
    Form for updating user profile details.
    """

    class Meta:
        model = Profile
        fields = [
            "full_name",
            "phone_number",
            "address_line_1",
            "address_line_2",
            "city",
            "state",
            "postal_code",
        ]

    def clean_full_name(self):
        name = self.cleaned_data.get("full_name")

        if not name or len(name.strip().split()) < 2:
            raise ValidationError("Please enter your full name (first and last name).")

        return name.strip()

    def clean_phone_number(self):
        phone = self.cleaned_data.get("phone_number")

        if phone:
            if not phone.isdigit():
                raise ValidationError("Phone number must contain only digits.")

            if len(phone) != 10:
                raise ValidationError("Phone number must be exactly 10 digits.")

        return phone

    def clean_postal_code(self):
        code = self.cleaned_data.get("postal_code")

        if code:
            if not code.isdigit():
                raise ValidationError("Postal code must contain only digits.")

            if len(code) != 6:
                raise ValidationError("Postal code must be exactly 6 digits.")

        return code

    def clean_city(self):
        city = self.cleaned_data.get("city")

        if city and not city.replace(" ", "").isalpha():
            raise ValidationError("City name must contain only letters.")

        return city

    def clean_state(self):
        state = self.cleaned_data.get("state")

        if state and not state.replace(" ", "").isalpha():
            raise ValidationError("State name must contain only letters.")

        return state

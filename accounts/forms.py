"""Authentication forms for The Saffron Nook.

Usernames and passwords are stored with Django's built-in User model:
passwords are hashed (PBKDF2 by default) and never saved in plain text.
"""
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.validators import UnicodeUsernameValidator

USERNAME_MAX_LENGTH = 30


class LoginForm(AuthenticationForm):
    """Username + password sign-in form."""

    username = forms.CharField(
        max_length=USERNAME_MAX_LENGTH,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter your username",
                "autocomplete": "username",
                "autocapitalize": "none",
                "autofocus": True,
                "maxlength": USERNAME_MAX_LENGTH,
                "aria-describedby": "login-username-help",
            }
        ),
    )
    password = forms.CharField(
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter your password",
                "autocomplete": "current-password",
            }
        ),
    )

    error_messages = {
        "invalid_login": (
            "That username and password don't match our records. "
            "Please check both and try again."
        ),
        "inactive": "This account has been deactivated.",
    }


class SignUpForm(UserCreationForm):
    """New-user registration form: username + password + confirmation."""

    username = forms.CharField(
        max_length=USERNAME_MAX_LENGTH,
        label="Username",
        help_text=(
            f"Up to {USERNAME_MAX_LENGTH} characters. Letters, digits and "
            "@ . + - _ only."
        ),
        validators=[UnicodeUsernameValidator()],
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Choose a username",
                "autocomplete": "username",
                "autocapitalize": "none",
                "autofocus": True,
                "maxlength": USERNAME_MAX_LENGTH,
            }
        ),
    )
    password1 = forms.CharField(
        label="Password",
        strip=False,
        help_text=(
            "At least 8 characters. Avoid common passwords or all-number "
            "passwords."
        ),
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Create a password",
                "autocomplete": "new-password",
            }
        ),
    )
    password2 = forms.CharField(
        label="Confirm Password",
        strip=False,
        help_text="Re-enter your password to confirm it.",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Repeat your password",
                "autocomplete": "new-password",
            }
        ),
    )

    class Meta(UserCreationForm.Meta):
        model = UserCreationForm.Meta.model
        fields = ("username",)

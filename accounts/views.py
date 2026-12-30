"""Authentication views: sign in, sign up and sign out."""
from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import FormView

from .forms import LoginForm, SignUpForm


class UserLoginView(auth_views.LoginView):
    """Sign in with username and password (supports ?next= redirects)."""

    template_name = "login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            f"Welcome back, {form.get_user().username}! Your table is always ready.",
        )
        return response


class SignUpView(FormView):
    """Register a new user, then send them to the sign-in page."""

    template_name = "signup.html"
    form_class = SignUpForm
    success_url = reverse_lazy("accounts:login")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("home")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        user = form.save()
        messages.success(
            self.request,
            f"Welcome to The Saffron Nook, {user.username}! Your account is ready "
            "— sign in below to continue.",
        )
        return super().form_valid(form)


class UserLogoutView(auth_views.LogoutView):
    """Sign out (POST only) and return to the landing page."""

    next_page = "/"

    def post(self, request, *args, **kwargs):
        was_authenticated = request.user.is_authenticated
        response = super().post(request, *args, **kwargs)
        if was_authenticated:
            messages.success(request, "You have been signed out. See you soon!")
        return response

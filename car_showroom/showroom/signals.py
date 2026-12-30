from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

from .models import LoginHistory


def get_client_ip(request):
    """Extract client IP address safely from the request."""
    if not request:
        return None
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        ip = x_forwarded_for.split(",")[0].strip()
    else:
        ip = request.META.get("REMOTE_ADDR")
    return ip or None


@receiver(user_logged_in)
def record_login_history(sender, request, user, **kwargs):
    """Save a LoginHistory entry in MySQL on every successful login."""
    name = user.get_full_name().strip()
    email = (user.email or "").strip()

    # Pull Google profile info if available (ensures accuracy on OAuth logins)
    try:
        from allauth.socialaccount.models import SocialAccount

        google_account = SocialAccount.objects.filter(
            user=user, provider="google"
        ).first()
        if google_account and isinstance(google_account.extra_data, dict):
            extra = google_account.extra_data
            if not name:
                name = str(extra.get("name", "")).strip()
            if not email:
                email = str(extra.get("email", "")).strip()
    except Exception:
        pass

    if not name:
        name = user.get_username()

    if not email:
        email = "unknown@example.com"

    browser = ""
    if request:
        browser = request.META.get("HTTP_USER_AGENT", "")[:500]

    LoginHistory.objects.create(
        user=user,
        name=name[:255],
        email=email,
        ip_address=get_client_ip(request),
        browser=browser,
    )

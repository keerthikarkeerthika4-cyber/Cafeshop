"""ASGI config for The Saffron Nook website."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "saffron_nook.settings")

application = get_asgi_application()

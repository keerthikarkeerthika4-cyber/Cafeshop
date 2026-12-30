"""WSGI config for The Saffron Nook website."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "saffron_nook.settings")

application = get_wsgi_application()

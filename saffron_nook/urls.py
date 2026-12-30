"""URL configuration for The Saffron Nook website."""
from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.generic import TemplateView
from django.views.static import serve

# The existing static pages are rendered through Django's template engine so
# they can show the signed-in / signed-out navigation state.
SITE_PAGES = [
    "index.html",
    "menu.html",
    "combos.html",
    "reviews.html",
    "about.html",
    "locations.html",
    "contact.html",
]

urlpatterns = [
    path("", TemplateView.as_view(template_name="index.html"), name="home"),
    path("admin/", admin.site.urls),
    path("", include("accounts.urls")),
]

for _page in SITE_PAGES:
    urlpatterns.append(
        path(_page, TemplateView.as_view(template_name=_page), name=_page[:-5])
    )

# In development, serve the site's existing relative asset folders
# (css/, js/, images/) at their original URLs so the pages keep working.
if settings.DEBUG:
    for _folder in ("css", "js", "images"):
        urlpatterns.append(
            re_path(
                rf"^{_folder}/(?P<path>.+)$",
                serve,
                {"document_root": settings.BASE_DIR / _folder},
            )
        )

from django.apps import AppConfig


class ShowroomConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "showroom"
    verbose_name = "Car Showroom"

    def ready(self):
        # Register user_logged_in signal handler
        import showroom.signals  # noqa: F401

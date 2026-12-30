from django.contrib import admin
from django.utils.html import format_html

from .models import Car, LoginHistory, TestDriveBooking


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = (
        "thumbnail",
        "brand",
        "name",
        "model_year",
        "price",
        "fuel_type",
        "transmission",
        "is_available",
        "is_featured",
    )
    list_display_links = ("thumbnail", "name")
    list_filter = ("brand", "fuel_type", "transmission", "is_available", "is_featured", "model_year")
    search_fields = ("name", "brand", "description")
    list_editable = ("price", "is_available", "is_featured")
    ordering = ("-created_at",)

    @admin.display(description="Photo")
    def thumbnail(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" alt="{}" style="height:40px;width:64px;object-fit:cover;border-radius:4px;" />',
                obj.image.url,
                obj.name,
            )
        return "—"


@admin.register(TestDriveBooking)
class TestDriveBookingAdmin(admin.ModelAdmin):
    list_display = ("car", "user", "date", "time", "phone", "status", "created_at")
    list_filter = ("status", "date", "car__brand")
    search_fields = ("user__email", "user__username", "user__first_name", "user__last_name", "car__name", "phone")
    list_editable = ("status",)
    date_hierarchy = "date"
    autocomplete_fields = ("car",)
    ordering = ("-date", "-time")


@admin.register(LoginHistory)
class LoginHistoryAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "login_time", "ip_address", "short_browser")
    search_fields = ("email", "name", "ip_address")
    list_filter = ("login_time",)
    readonly_fields = ("user", "name", "email", "login_time", "ip_address", "browser")
    ordering = ("-login_time",)
    date_hierarchy = "login_time"

    @admin.display(description="Browser / User Agent")
    def short_browser(self, obj):
        if len(obj.browser) > 65:
            return f"{obj.browser[:65]}..."
        return obj.browser or "—"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

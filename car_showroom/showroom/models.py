from django.conf import settings
from django.db import models


class Car(models.Model):
    FUEL_CHOICES = [
        ("petrol", "Petrol"),
        ("diesel", "Diesel"),
        ("electric", "Electric"),
        ("hybrid", "Hybrid"),
        ("cng", "CNG"),
    ]

    TRANSMISSION_CHOICES = [
        ("manual", "Manual"),
        ("automatic", "Automatic"),
        ("cvt", "CVT"),
        ("dct", "DCT"),
    ]

    name = models.CharField(max_length=150)
    brand = models.CharField(max_length=100, db_index=True)
    model_year = models.PositiveSmallIntegerField()
    price = models.DecimalField(max_digits=12, decimal_places=2, db_index=True)
    fuel_type = models.CharField(max_length=20, choices=FUEL_CHOICES, db_index=True)
    transmission = models.CharField(max_length=20, choices=TRANSMISSION_CHOICES)
    mileage = models.CharField(
        max_length=50,
        help_text="Example: '18.5 km/l' or '480 km range'",
    )
    description = models.TextField()
    image = models.ImageField(upload_to="cars/", blank=True, null=True)
    is_available = models.BooleanField(default=True, db_index=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_featured", "-created_at"]
        verbose_name = "Car"
        verbose_name_plural = "Cars"

    def __str__(self):
        return f"{self.brand} {self.name} ({self.model_year})"


class TestDriveBooking(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="test_drive_bookings",
    )
    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name="bookings",
    )
    date = models.DateField()
    time = models.TimeField()
    phone = models.CharField(max_length=20)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-time"]
        verbose_name = "Test Drive Booking"
        verbose_name_plural = "Test Drive Bookings"

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.car.name} on {self.date}"


class LoginHistory(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="login_history",
    )
    name = models.CharField(max_length=255)
    email = models.EmailField(db_index=True)
    login_time = models.DateTimeField(auto_now_add=True, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    browser = models.CharField(max_length=500, blank=True)

    class Meta:
        ordering = ["-login_time"]
        verbose_name = "Login History"
        verbose_name_plural = "Login History"

    def __str__(self):
        return f"{self.email} logged in at {self.login_time:%Y-%m-%d %H:%M}"

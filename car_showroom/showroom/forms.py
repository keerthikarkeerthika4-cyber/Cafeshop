import re
from datetime import date, time
from django import forms
from django.core.exceptions import ValidationError

from .models import TestDriveBooking


class TestDriveBookingForm(forms.ModelForm):
    class Meta:
        model = TestDriveBooking
        fields = ("date", "time", "phone")
        widgets = {
            "date": forms.DateInput(
                attrs={
                    "type": "date",
                    "class": "form-control",
                    "min": date.today().isoformat(),
                }
            ),
            "time": forms.TimeInput(
                attrs={
                    "type": "time",
                    "class": "form-control",
                    "min": "09:00",
                    "max": "19:00",
                }
            ),
            "phone": forms.TextInput(
                attrs={
                    "type": "tel",
                    "class": "form-control",
                    "placeholder": "e.g., +91 98765 43210",
                }
            ),
        }

    def __init__(self, *args, user=None, car=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.car = car
        self.fields["date"].widget.attrs["min"] = date.today().isoformat()

    def clean_date(self):
        booking_date = self.cleaned_data["date"]
        if booking_date < date.today():
            raise ValidationError("Please select today or a future date.")
        return booking_date

    def clean_time(self):
        booking_time = self.cleaned_data["time"]
        opening = time(9, 0)
        closing = time(19, 0)
        if booking_time < opening or booking_time > closing:
            raise ValidationError("Test drives are available between 9:00 AM and 7:00 PM.")
        return booking_time

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        digits = re.sub(r"\D", "", phone)
        if len(digits) < 10 or len(digits) > 15:
            raise ValidationError("Enter a valid phone number containing 10 to 15 digits.")
        return phone

    def clean(self):
        cleaned = super().clean()
        booking_date = cleaned.get("date")
        booking_time = cleaned.get("time")

        if self.car and not self.car.is_available:
            raise ValidationError("This car is currently unavailable for test drives.")

        if self.user and self.car and booking_date and booking_time:
            exists = TestDriveBooking.objects.filter(
                user=self.user,
                car=self.car,
                date=booking_date,
                time=booking_time,
                status__in=("pending", "confirmed"),
            ).exists()
            if exists:
                raise ValidationError(
                    "You already have an active booking for this car at the selected date and time."
                )
        return cleaned

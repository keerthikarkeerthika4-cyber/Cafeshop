from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import TestDriveBookingForm
from .models import Car, TestDriveBooking


def home(request):
    """Home page showing featured cars (swap home.html with your own landing page)."""
    featured_cars = Car.objects.filter(is_available=True, is_featured=True)[:6]
    if not featured_cars:
        featured_cars = Car.objects.filter(is_available=True)[:6]
    return render(
        request,
        "showroom/home.html",
        {"featured_cars": featured_cars},
    )


def car_list(request):
    """Car listing page with search by name and filter by brand, fuel type, and price."""
    cars = Car.objects.filter(is_available=True)

    query = request.GET.get("q", "").strip()
    brand = request.GET.get("brand", "").strip()
    fuel_type = request.GET.get("fuel_type", "").strip()
    min_price = request.GET.get("min_price", "").strip()
    max_price = request.GET.get("max_price", "").strip()

    if query:
        cars = cars.filter(name__icontains=query)
    if brand:
        cars = cars.filter(brand__iexact=brand)
    if fuel_type:
        cars = cars.filter(fuel_type=fuel_type)

    if min_price:
        try:
            cars = cars.filter(price__gte=Decimal(min_price))
        except InvalidOperation:
            messages.warning(request, "Invalid minimum price entered.")

    if max_price:
        try:
            cars = cars.filter(price__lte=Decimal(max_price))
        except InvalidOperation:
            messages.warning(request, "Invalid maximum price entered.")

    brands = (
        Car.objects.filter(is_available=True)
        .values_list("brand", flat=True)
        .distinct()
        .order_by("brand")
    )

    context = {
        "cars": cars,
        "brands": brands,
        "fuel_choices": Car.FUEL_CHOICES,
        "filters": {
            "q": query,
            "brand": brand,
            "fuel_type": fuel_type,
            "min_price": min_price,
            "max_price": max_price,
        },
    }
    return render(request, "showroom/car_list.html", context)


def car_detail(request, pk):
    """Car detail page showing full specifications and test drive CTA."""
    car = get_object_or_404(Car, pk=pk)
    return render(request, "showroom/car_detail.html", {"car": car})


@login_required
def book_test_drive(request, pk):
    """Authenticated test drive booking form for a specific car."""
    car = get_object_or_404(Car, pk=pk)

    if not car.is_available:
        messages.error(request, "Sorry, this vehicle is currently unavailable for test drives.")
        return redirect("showroom:car_detail", pk=car.pk)

    if request.method == "POST":
        form = TestDriveBookingForm(request.POST, user=request.user, car=car)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.car = car
            booking.status = "pending"
            booking.save()
            messages.success(
                request,
                f"Your test drive for {car.brand} {car.name} on {booking.date} at {booking.time:%H:%M} has been requested.",
            )
            return redirect("showroom:my_bookings")
    else:
        form = TestDriveBookingForm(user=request.user, car=car)

    return render(
        request,
        "showroom/book_test_drive.html",
        {"car": car, "form": form},
    )


@login_required
def my_bookings(request):
    """Show the currently logged-in user's test drive bookings."""
    bookings = (
        TestDriveBooking.objects.filter(user=request.user)
        .select_related("car")
        .order_by("-date", "-time")
    )
    return render(request, "showroom/my_bookings.html", {"bookings": bookings})


@login_required
@require_POST
def cancel_booking(request, pk):
    """Allow a customer to cancel their own pending/confirmed booking."""
    booking = get_object_or_404(TestDriveBooking, pk=pk, user=request.user)
    if booking.status in ("pending", "confirmed"):
        booking.status = "cancelled"
        booking.save(update_fields=["status"])
        messages.info(request, "Your booking has been cancelled.")
    else:
        messages.warning(request, "This booking can no longer be cancelled.")
    return redirect("showroom:my_bookings")

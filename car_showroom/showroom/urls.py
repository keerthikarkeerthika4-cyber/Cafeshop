from django.urls import path
from . import views

app_name = "showroom"

urlpatterns = [
    path("", views.home, name="home"),
    path("cars/", views.car_list, name="car_list"),
    path("cars/<int:pk>/", views.car_detail, name="car_detail"),
    path("cars/<int:pk>/book/", views.book_test_drive, name="book_test_drive"),
    path("my-bookings/", views.my_bookings, name="my_bookings"),
    path("my-bookings/<int:pk>/cancel/", views.cancel_booking, name="cancel_booking"),
]

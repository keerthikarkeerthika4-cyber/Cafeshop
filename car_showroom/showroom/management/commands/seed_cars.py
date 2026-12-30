from decimal import Decimal
from django.core.management.base import BaseCommand
from showroom.models import Car


SAMPLE_CARS = [
    {
        "name": "Camry Hybrid",
        "brand": "Toyota",
        "model_year": 2025,
        "price": Decimal("4650000.00"),
        "fuel_type": "hybrid",
        "transmission": "cvt",
        "mileage": "23.2 km/l",
        "description": "Executive hybrid sedan combining whisper-quiet electric assist, spacious rear seating, and renowned Toyota reliability.",
        "is_available": True,
        "is_featured": True,
    },
    {
        "name": "3 Series M340i",
        "brand": "BMW",
        "model_year": 2025,
        "price": Decimal("7490000.00"),
        "fuel_type": "petrol",
        "transmission": "automatic",
        "mileage": "13.0 km/l",
        "description": "Performance-tuned inline-six sport sedan delivering sharp handling, xDrive grip, and driver-focused luxury.",
        "is_available": True,
        "is_featured": True,
    },
    {
        "name": "Ioniq 5",
        "brand": "Hyundai",
        "model_year": 2025,
        "price": Decimal("4605000.00"),
        "fuel_type": "electric",
        "transmission": "automatic",
        "mileage": "631 km range",
        "description": "Futuristic all-electric crossover with ultra-fast 800V charging, flat lounge floor, and minimalist cabin comfort.",
        "is_available": True,
        "is_featured": True,
    },
    {
        "name": "XUV700 AX7",
        "brand": "Mahindra",
        "model_year": 2025,
        "price": Decimal("2299000.00"),
        "fuel_type": "diesel",
        "transmission": "automatic",
        "mileage": "16.5 km/l",
        "description": "Feature-packed three-row SUV offering panoramic skyroof, dual HD displays, and confident highway cruising.",
        "is_available": True,
        "is_featured": False,
    },
    {
        "name": "Virtus GT Plus",
        "brand": "Volkswagen",
        "model_year": 2024,
        "price": Decimal("1940000.00"),
        "fuel_type": "petrol",
        "transmission": "dct",
        "mileage": "19.6 km/l",
        "description": "Crisp German engineering paired with a punchy turbo-petrol engine and precise 7-speed DSG transmission.",
        "is_available": True,
        "is_featured": False,
    },
    {
        "name": "Nexon EV Empowered+",
        "brand": "Tata",
        "model_year": 2025,
        "price": Decimal("1699000.00"),
        "fuel_type": "electric",
        "transmission": "automatic",
        "mileage": "465 km range",
        "description": "Urban electric SUV built for effortless daily commutes with connected tech and five-star safety credentials.",
        "is_available": True,
        "is_featured": True,
    },
]


class Command(BaseCommand):
    help = "Seed the database with sample showroom cars (safe to run multiple times)."

    def handle(self, *args, **options):
        created_count = 0
        for car_data in SAMPLE_CARS:
            _, created = Car.objects.get_or_create(
                name=car_data["name"],
                brand=car_data["brand"],
                model_year=car_data["model_year"],
                defaults=car_data,
            )
            if created:
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeding complete. Added {created_count} new car(s) "
                f"(total cars in database: {Car.objects.count()})."
            )
        )

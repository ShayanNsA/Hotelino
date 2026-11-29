
from django.core.management.base import BaseCommand
from django.db import transaction
from datetime import time

from hotels.models import City, Hotel, Amenity


class Command(BaseCommand):
    help = "Create sample cities, hotels and amenities"

    @transaction.atomic
    def handle(self, *args, **options):

        # 1. Create amenities
        amenities_data = [
            "وای‌فای رایگان",
            "پارکینگ",
            "رستوران",
            "استخر",
            "صبحانه رایگان",
            "سالن ورزشی",
            "خشکشویی",
            "پذیرش ۲۴ ساعته",
        ]

        amenities = []

        for name in amenities_data:
            amenity, created = Amenity.objects.get_or_create(
                name=name,
                defaults={"category": Amenity.Category.HOTEL}
            )
            amenities.append(amenity)

        # 2. Sample hotels
        hotels_data = [
            {
                "name": "هتل آذربایجان",
                "city": "تبریز",
                "province": "آذربایجان شرقی",
                "address": "خیابان امام، مرکز شهر",
                "description": "هتلی زیبا با دسترسی مناسب به مراکز دیدنی تبریز.",
                "phone": "04133330001",
                "stars": 4,
                "amenities": [0, 1, 2, 4, 7],
            },
            {
                "name": "هتل پارسیان آزادی",
                "city": "تهران",
                "province": "تهران",
                "address": "خیابان ولیعصر، تهران",
                "description": "اقامتی راحت با امکانات مناسب برای سفرهای کاری و تفریحی.",
                "phone": "02122000001",
                "stars": 5,
                "amenities": [0, 1, 2, 3, 5, 7],
            },
            {
                "name": "هتل نقش جهان",
                "city": "اصفهان",
                "province": "اصفهان",
                "address": "نزدیک میدان نقش جهان",
                "description": "هتلی با حال‌وهوای سنتی در نزدیکی جاذبه‌های تاریخی اصفهان.",
                "phone": "03132220001",
                "stars": 4,
                "amenities": [0, 2, 4, 7],
            },
            {
                "name": "هتل شیراز",
                "city": "شیراز",
                "province": "فارس",
                "address": "بلوار قرآن، شیراز",
                "description": "اقامتی آرام در شهر شعر و باغ‌های ایرانی.",
                "phone": "07132220001",
                "stars": 5,
                "amenities": [0, 1, 2, 3, 4, 5, 7],
            },
            {
                "name": "هتل خراسان",
                "city": "مشهد",
                "province": "خراسان رضوی",
                "address": "خیابان امام رضا، مشهد",
                "description": "هتلی مناسب برای زائران و مسافران شهر مشهد.",
                "phone": "05132220001",
                "stars": 3,
                "amenities": [0, 1, 2, 4, 7],
            },
            {
                "name": "هتل باغ ایرانی",
                "city": "یزد",
                "province": "یزد",
                "address": "بافت تاریخی یزد",
                "description": "اقامتگاهی با معماری سنتی و فضای آرام.",
                "phone": "03536220001",
                "stars": 3,
                "amenities": [0, 2, 4, 7],
            },
            {
                "name": "هتل ساحل آبی",
                "city": "کیش",
                "province": "هرمزگان",
                "address": "نزدیک ساحل، جزیره کیش",
                "description": "هتلی ساحلی برای تجربه سفری تفریحی در جزیره کیش.",
                "phone": "07644440001",
                "stars": 5,
                "amenities": [0, 1, 2, 3, 4, 5, 7],
            },
            {
                "name": "هتل رامسر",
                "city": "رامسر",
                "province": "مازندران",
                "address": "بلوار معلم، رامسر",
                "description": "اقامتی دلنشین در طبیعت سرسبز شمال ایران.",
                "phone": "01155220001",
                "stars": 4,
                "amenities": [0, 1, 2, 3, 4, 7],
            },
            {
                "name": "هتل سنتی قزوین",
                "city": "قزوین",
                "province": "قزوین",
                "address": "مرکز شهر، قزوین",
                "description": "اقامتگاهی با فضای سنتی و دسترسی مناسب به اماکن تاریخی.",
                "phone": "02832220001",
                "stars": 3,
                "amenities": [0, 2, 4, 7],
            },
            {
                "name": "هتل کویر",
                "city": "کرمان",
                "province": "کرمان",
                "address": "بلوار جمهوری، کرمان",
                "description": "هتلی مناسب برای گردشگران و مسافران شهر کرمان.",
                "phone": "03432220001",
                "stars": 4,
                "amenities": [0, 1, 2, 4, 7],
            },
        ]

        # 3. Create cities and hotels
        created_count = 0
        updated_count = 0

        for data in hotels_data:

            city, _ = City.objects.get_or_create(
                name=data["city"],
                province=data["province"]
            )

            hotel, created = Hotel.objects.update_or_create(
                name=data["name"],
                city=city,
                defaults={
                    "address": data["address"],
                    "description": data["description"],
                    "phone_number": data["phone"],
                    "star_rating": data["stars"],
                    "check_in_time": time(14, 0),
                    "check_out_time": time(12, 0),
                    "status": Hotel.Status.ACTIVE,
                }
            )

            # 4. Connect hotel amenities
            hotel.amenities.set(
                [amenities[index] for index in data["amenities"]]
            )

            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed completed! Created: {created_count}, Updated: {updated_count}"
            )
        )

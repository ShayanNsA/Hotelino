
from pathlib import Path
from datetime import time

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from hotels.models import City, Hotel, Amenity, HotelImage


class Command(BaseCommand):
    help = "Create 30 sample hotels in 10 cities with images"

    @transaction.atomic
    def handle(self, *args, **options):

        # 1. Find hotel images
        image_folder = Path(settings.MEDIA_ROOT)

        if not image_folder.exists():
            raise CommandError(
                f"Image folder not found: {image_folder}"
            )

        image_files = sorted(
            [
                file for file in image_folder.iterdir()
                if file.is_file()
                and file.suffix.lower() in (
                    ".jpg", ".jpeg", ".png", ".webp"
                )
            ],
            key=lambda file: file.name.lower()
        )

        if len(image_files) < 30:
            raise CommandError(
                f"30 images are required, but only {len(image_files)} found."
            )

        # 2. Create amenities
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
            amenity, _ = Amenity.objects.get_or_create(
                name=name,
                defaults={
                    "category": Amenity.Category.HOTEL
                }
            )
            amenities.append(amenity)

        # 3. Define 30 hotels
        hotels_data = [

            # Tabriz
            {
                "name": "هتل آذربایجان",
                "city": "تبریز",
                "province": "آذربایجان شرقی",
                "address": "خیابان امام، مرکز شهر",
                "description": "هتلی با دسترسی مناسب به مراکز دیدنی تبریز.",
                "phone": "04133330001",
                "stars": 4,
                "amenities": [0, 1, 2, 4, 7],
            },
            {
                "name": "هتل شهریار",
                "city": "تبریز",
                "province": "آذربایجان شرقی",
                "address": "بلوار ائل‌گلی، تبریز",
                "description": "هتلی مدرن با امکانات رفاهی مناسب.",
                "phone": "04133330002",
                "stars": 5,
                "amenities": [0, 1, 2, 3, 5, 7],
            },
            {
                "name": "هتل کایا",
                "city": "تبریز",
                "province": "آذربایجان شرقی",
                "address": "بزرگراه پاسداران، تبریز",
                "description": "اقامتی راحت با امکانات متنوع در شهر تبریز.",
                "phone": "04133330003",
                "stars": 4,
                "amenities": [0, 1, 2, 4, 5, 7],
            },

            # Tehran
            {
                "name": "هتل پارسیان آزادی",
                "city": "تهران",
                "province": "تهران",
                "address": "خیابان ولیعصر، تهران",
                "description": "هتلی لوکس با امکانات کامل برای سفرهای کاری و تفریحی.",
                "phone": "02122000001",
                "stars": 5,
                "amenities": [0, 1, 2, 3, 5, 7],
            },
            {
                "name": "هتل بزرگ تهران",
                "city": "تهران",
                "province": "تهران",
                "address": "خیابان ولیعصر، تهران",
                "description": "هتلی با موقعیت مناسب در مرکز تهران.",
                "phone": "02122000002",
                "stars": 4,
                "amenities": [0, 1, 2, 4, 5, 7],
            },
            {
                "name": "هتل اسپیناس",
                "city": "تهران",
                "province": "تهران",
                "address": "بلوار کشاورز، تهران",
                "description": "هتلی مدرن با طراحی زیبا و خدمات رفاهی.",
                "phone": "02122000003",
                "stars": 5,
                "amenities": [0, 1, 2, 3, 4, 5, 7],
            },

            # Isfahan
            {
                "name": "هتل نقش جهان",
                "city": "اصفهان",
                "province": "اصفهان",
                "address": "نزدیک میدان نقش جهان",
                "description": "اقامتگاهی نزدیک به جاذبه‌های تاریخی اصفهان.",
                "phone": "03132220001",
                "stars": 4,
                "amenities": [0, 2, 4, 7],
            },
            {
                "name": "هتل عباسی",
                "city": "اصفهان",
                "province": "اصفهان",
                "address": "خیابان چهارباغ عباسی",
                "description": "هتلی با معماری سنتی و فضای چشم‌نواز.",
                "phone": "03132220002",
                "stars": 5,
                "amenities": [0, 1, 2, 3, 4, 7],
            },
            {
                "name": "هتل کوثر",
                "city": "اصفهان",
                "province": "اصفهان",
                "address": "بلوار ملت، اصفهان",
                "description": "هتلی مناسب برای سفرهای خانوادگی و تفریحی.",
                "phone": "03132220003",
                "stars": 4,
                "amenities": [0, 1, 2, 3, 5, 7],
            },

            # Shiraz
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
                "name": "هتل پارس شیراز",
                "city": "شیراز",
                "province": "فارس",
                "address": "خیابان زند، شیراز",
                "description": "هتلی مجهز با دسترسی مناسب به مرکز شهر.",
                "phone": "07132220002",
                "stars": 4,
                "amenities": [0, 1, 2, 4, 5, 7],
            },
            {
                "name": "هتل چمران",
                "city": "شیراز",
                "province": "فارس",
                "address": "بلوار چمران، شیراز",
                "description": "هتلی مرتفع با چشم‌انداز زیبای شهر شیراز.",
                "phone": "07132220003",
                "stars": 5,
                "amenities": [0, 1, 2, 3, 5, 7],
            },

            # Mashhad
            {
                "name": "هتل خراسان",
                "city": "مشهد",
                "province": "خراسان رضوی",
                "address": "خیابان امام رضا، مشهد",
                "description": "هتلی مناسب برای سفرهای زیارتی و خانوادگی.",
                "phone": "05132220001",
                "stars": 3,
                "amenities": [0, 1, 2, 4, 7],
            },
            {
                "name": "هتل درویشی",
                "city": "مشهد",
                "province": "خراسان رضوی",
                "address": "خیابان امام رضا، مشهد",
                "description": "هتلی لوکس با امکانات رفاهی متنوع.",
                "phone": "05132220002",
                "stars": 5,
                "amenities": [0, 1, 2, 3, 4, 5, 7],
            },
            {
                "name": "هتل الماس",
                "city": "مشهد",
                "province": "خراسان رضوی",
                "address": "خیابان امام رضا، مشهد",
                "description": "اقامتگاهی مجهز با موقعیت مناسب در مشهد.",
                "phone": "05132220003",
                "stars": 4,
                "amenities": [0, 1, 2, 4, 5, 7],
            },

            # Kish
            {
                "name": "هتل ساحل آبی",
                "city": "کیش",
                "province": "هرمزگان",
                "address": "نزدیک ساحل، جزیره کیش",
                "description": "اقامتی تفریحی در نزدیکی ساحل زیبای کیش.",
                "phone": "07644440001",
                "stars": 5,
                "amenities": [0, 1, 2, 3, 4, 5, 7],
            },
            {
                "name": "هتل صدف",
                "city": "کیش",
                "province": "هرمزگان",
                "address": "مرکز جزیره کیش",
                "description": "هتلی زیبا با دسترسی مناسب به مراکز خرید.",
                "phone": "07644440002",
                "stars": 4,
                "amenities": [0, 1, 2, 4, 7],
            },
            {
                "name": "هتل داریوش",
                "city": "کیش",
                "province": "هرمزگان",
                "address": "میدان داریوش، جزیره کیش",
                "description": "هتلی با معماری الهام‌گرفته از ایران باستان.",
                "phone": "07644440003",
                "stars": 5,
                "amenities": [0, 1, 2, 3, 4, 5, 7],
            },

            # Ramsar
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
                "name": "هتل بام سبز",
                "city": "رامسر",
                "province": "مازندران",
                "address": "منطقه تله‌کابین رامسر",
                "description": "اقامتگاهی با چشم‌انداز کوهستان و جنگل.",
                "phone": "01155220002",
                "stars": 4,
                "amenities": [0, 2, 4, 7],
            },
            {
                "name": "هتل ساحلی رامسر",
                "city": "رامسر",
                "province": "مازندران",
                "address": "نزدیک ساحل دریای خزر",
                "description": "هتلی مناسب برای سفرهای خانوادگی در شمال.",
                "phone": "01155220003",
                "stars": 3,
                "amenities": [0, 1, 2, 3, 4, 7],
            },

            # Yazd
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
                "name": "هتل داد",
                "city": "یزد",
                "province": "یزد",
                "address": "خیابان دهم فروردین، یزد",
                "description": "هتلی سنتی در قلب بافت تاریخی شهر یزد.",
                "phone": "03536220002",
                "stars": 4,
                "amenities": [0, 1, 2, 3, 4, 7],
            },
            {
                "name": "هتل مشیرالممالک",
                "city": "یزد",
                "province": "یزد",
                "address": "خیابان انقلاب، یزد",
                "description": "هتلی با معماری اصیل ایرانی و باغی زیبا.",
                "phone": "03536220003",
                "stars": 4,
                "amenities": [0, 1, 2, 4, 7],
            },

            # Qazvin
            {
                "name": "هتل سنتی قزوین",
                "city": "قزوین",
                "province": "قزوین",
                "address": "مرکز شهر، قزوین",
                "description": "اقامتگاهی با فضای سنتی و دسترسی مناسب.",
                "phone": "02832220001",
                "stars": 3,
                "amenities": [0, 2, 4, 7],
            },
            {
                "name": "هتل ایرانیان",
                "city": "قزوین",
                "province": "قزوین",
                "address": "بلوار آزادگان، قزوین",
                "description": "هتلی مدرن برای اقامت در شهر قزوین.",
                "phone": "02832220002",
                "stars": 4,
                "amenities": [0, 1, 2, 4, 5, 7],
            },
            {
                "name": "هتل البرز",
                "city": "قزوین",
                "province": "قزوین",
                "address": "خیابان طالقانی، قزوین",
                "description": "هتلی ساده و راحت با دسترسی شهری مناسب.",
                "phone": "02832220003",
                "stars": 3,
                "amenities": [0, 1, 2, 4, 7],
            },

            # Kerman
            {
                "name": "هتل کویر",
                "city": "کرمان",
                "province": "کرمان",
                "address": "بلوار جمهوری، کرمان",
                "description": "هتلی مناسب برای گردشگران و مسافران کرمان.",
                "phone": "03432220001",
                "stars": 4,
                "amenities": [0, 1, 2, 4, 7],
            },
            {
                "name": "هتل پارس کرمان",
                "city": "کرمان",
                "province": "کرمان",
                "address": "خیابان جمهوری، کرمان",
                "description": "هتلی مجهز با امکانات مناسب برای خانواده‌ها.",
                "phone": "03432220002",
                "stars": 5,
                "amenities": [0, 1, 2, 3, 4, 5, 7],
            },
            {
                "name": "هتل جهانگردی کرمان",
                "city": "کرمان",
                "province": "کرمان",
                "address": "بلوار جمهوری، کرمان",
                "description": "اقامتگاهی آرام با دسترسی مناسب به جاذبه‌های کرمان.",
                "phone": "03432220003",
                "stars": 3,
                "amenities": [0, 1, 2, 4, 7],
            },
        ]

        # 4. Create cities, hotels and connect amenities
        created_count = 0
        updated_count = 0

        for index, data in enumerate(hotels_data):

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

            hotel.amenities.set(
                [amenities[i] for i in data["amenities"]]
            )

            # 5. Assign one image to each hotel
            image_file = image_files[index]

            # Store the image path relative to MEDIA_ROOT
            image_relative_path = f"hotel_photos/{image_file.name}"

            # Remove old primary image status if the image changed
            hotel.images.filter(is_primary=True).exclude(
                image=image_relative_path
            ).update(is_primary=False)

            HotelImage.objects.update_or_create(
                hotel=hotel,
                image=image_relative_path,
                defaults={
                    "is_primary": True,
                    "sort_order": 0,
                }
            )

            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed completed! "
                f"Created: {created_count}, "
                f"Updated: {updated_count}, "
                f"Images assigned: 30"
            )
        )

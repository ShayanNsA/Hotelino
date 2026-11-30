from django.db.models import Q, Prefetch
from django.shortcuts import render, get_object_or_404

from .models import Hotel, City, HotelImage
from rooms.models import RoomType


def home(request):
    search = request.GET.get("q", "").strip()
    city_id = request.GET.get("city", "").strip()

    hotels = (
        Hotel.objects
        .filter(status=Hotel.Status.ACTIVE)
        .select_related("city")
        .prefetch_related(
            Prefetch(
                "images",
                queryset=HotelImage.objects.order_by(
                    "-is_primary", "sort_order"
                )
            )
        )
    )

    if search:
        hotels = hotels.filter(
            Q(name__icontains=search)
            | Q(city__name__icontains=search)
            | Q(city__province__icontains=search)
        )

    if city_id.isdigit():
        hotels = hotels.filter(city_id=int(city_id))

    # نمایش ۱۰ هتل تصادفی
    hotels = hotels.order_by("?")[:10]

    cities = City.objects.order_by("name")

    return render(
        request,
        "hotels/home.html",
        {
            "hotels": hotels,
            "cities": cities,
            "search": search,
            "selected_city": city_id,
        },
    )


def hotel_detail(request, slug):
    hotel = get_object_or_404(
        Hotel.objects
        .filter(status=Hotel.Status.ACTIVE)
        .select_related("city")
        .prefetch_related("images", "amenities"),
        slug=slug,
    )

    room_types = (
        RoomType.objects
        .filter(
            hotel=hotel,
            is_active=True,
            approval_status=RoomType.ApprovalStatus.APPROVED,
        )
        .order_by("base_price")
    )

    return render(
        request,
        "hotels/hotel_detail.html",
        {
            "hotel": hotel,
            "room_types": room_types,
        },
    )
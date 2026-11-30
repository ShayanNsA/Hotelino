
from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods

from hotels.models import Hotel
from rooms.models import RoomType, RoomInventory
from .models import Booking, BookingItem


def booking_status(*candidates):
    """
    اگر مقدار وضعیت در choices مدل وجود داشته باشد همان را برمی‌گرداند.
    """

    choices = [
        value
        for value, label in Booking._meta.get_field("status").choices
    ]

    for candidate in candidates:
        if candidate in choices:
            return candidate

    return candidates[0]


PENDING_STATUS = booking_status("PENDING_PAYMENT", "PENDING")
CONFIRMED_STATUS = booking_status("CONFIRMED", "PAID")


def stay_dates(check_in, check_out):

    current_date = check_in

    while current_date < check_out:

        yield current_date

        current_date += timedelta(days=1)


def get_room_inventory(room_type, check_in, check_out, lock=False):
    """
    برای هر شب اقامت، رکورد موجودی را می‌گیرد.
    اگر رکورد وجود نداشته باشد، تعداد کل اتاق‌ها را موجودی اولیه می‌گذارد.
    """

    inventories = []

    for day in stay_dates(check_in, check_out):

        queryset = RoomInventory.objects.all()

        if lock:
            queryset = queryset.select_for_update()

        inventory, created = queryset.get_or_create(
            room_type=room_type,
            date=day,
            defaults={
                "total_units": room_type.total_rooms,
                "reserved_units": 0,
            },
        )

        inventories.append(inventory)

    return inventories


@login_required
@require_http_methods(["GET", "POST"])
def booking_create(request, hotel_id):

    hotel = get_object_or_404(
        Hotel,
        id=hotel_id,
        status=Hotel.Status.ACTIVE,
    )

    room_types = RoomType.objects.filter(
        hotel=hotel,
        is_active=True,
        approval_status=RoomType.ApprovalStatus.APPROVED,
    )

    if request.method == "GET":

        return render(
            request,
            "booking/create.html",
            {
                "hotel": hotel,
                "room_types": room_types,
            },
        )

    # خواندن اطلاعات فرم
    room_type_id = request.POST.get("room_type")
    check_in_raw = request.POST.get("check_in")
    check_out_raw = request.POST.get("check_out")
    quantity_raw = request.POST.get("quantity")

    # بررسی نوع اتاق
    room_type = get_object_or_404(
        room_types,
        id=room_type_id,
    )

    # بررسی تاریخ‌ها و تعداد اتاق
    try:

        check_in = date.fromisoformat(check_in_raw)
        check_out = date.fromisoformat(check_out_raw)
        quantity = int(quantity_raw)

    except (TypeError, ValueError):

        messages.error(
            request,
            "اطلاعات واردشده معتبر نیست."
        )

        return redirect(
            "hotels:detail",
            slug=hotel.slug,
        )

    if check_in < date.today():

        messages.error(
            request,
            "تاریخ ورود نمی‌تواند در گذشته باشد."
        )

        return redirect(
            "hotels:detail",
            slug=hotel.slug,
        )

    if check_out <= check_in:

        messages.error(
            request,
            "تاریخ خروج باید بعد از تاریخ ورود باشد."
        )

        return redirect(
            "hotels:detail",
            slug=hotel.slug,
        )

    if quantity < 1:

        messages.error(
            request,
            "تعداد اتاق باید حداقل یک باشد."
        )

        return redirect(
            "hotels:detail",
            slug=hotel.slug,
        )

    # محاسبه قیمت
    nights = (check_out - check_in).days

    unit_price = room_type.base_price

    total_amount = unit_price * quantity * nights

    # بررسی موجودی تمام روزهای اقامت
    inventories = get_room_inventory(
        room_type,
        check_in,
        check_out,
    )

    for inventory in inventories:

        if inventory.available_units < quantity:

            messages.error(
                request,
                f"برای تاریخ {inventory.date} تعداد اتاق کافی نیست."
            )

            return redirect(
                "hotels:detail",
                slug=hotel.slug,
            )

    # ثبت رزرو و آیتم آن
    with transaction.atomic():

        booking = Booking.objects.create(
            customer=request.user,
            hotel=hotel,
            check_in=check_in,
            check_out=check_out,
            status=PENDING_STATUS,
            total_amount=total_amount,
        )

        BookingItem.objects.create(
            booking=booking,
            room_type=room_type,
            quantity=quantity,
            unit_price=unit_price,
            line_total=total_amount,
        )

    return redirect(
        "booking:payment",
        booking_id=booking.id,
    )


@login_required
@require_http_methods(["GET", "POST"])
def demo_payment(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        customer=request.user,
    )

    if request.method == "POST":

        with transaction.atomic():

            # گرفتن دوباره رزرو با قفل تراکنش
            booking = get_object_or_404(
                Booking.objects.select_for_update(),
                id=booking_id,
                customer=request.user,
            )

            # جلوگیری از ثبت پرداخت تکراری
            if booking.status == CONFIRMED_STATUS:

                return redirect(
                    "booking:success",
                    booking_id=booking.id,
                )

            items = list(
                BookingItem.objects.filter(
                    booking=booking
                ).select_related("room_type")
            )

            inventory_updates = []

            # ابتدا موجودی تمام آیتم‌ها بررسی می‌شود
            for item in items:

                inventories = get_room_inventory(
                    item.room_type,
                    booking.check_in,
                    booking.check_out,
                    lock=True,
                )

                for inventory in inventories:

                    if inventory.available_units < item.quantity:

                        messages.error(
                            request,
                            f"موجودی اتاق {item.room_type.name} "
                            f"در تاریخ {inventory.date} کافی نیست."
                        )

                        return redirect(
                            "booking:payment",
                            booking_id=booking.id,
                        )

                    inventory_updates.append(
                        (inventory, item.quantity)
                    )

            # پس از تأیید موجودی، تعداد اتاق‌های رزروشده افزایش می‌یابد
            for inventory, quantity in inventory_updates:

                inventory.reserved_units += quantity

                inventory.save(
                    update_fields=["reserved_units"]
                )

            # تأیید رزرو
            booking.status = CONFIRMED_STATUS

            booking.save(
                update_fields=["status"]
            )

        messages.success(
            request,
            "پرداخت آزمایشی با موفقیت انجام شد."
        )

        return redirect(
            "booking:success",
            booking_id=booking.id,
        )

    items = BookingItem.objects.filter(
        booking=booking
    ).select_related("room_type")

    return render(
        request,
        "booking/payment.html",
        {
            "booking": booking,
            "items": items,
        },
    )


@login_required
def booking_success(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        customer=request.user,
    )

    items = BookingItem.objects.filter(
        booking=booking
    ).select_related("room_type")

    return render(
        request,
        "booking/success.html",
        {
            "booking": booking,
            "items": items,
            "is_confirmed": booking.status == CONFIRMED_STATUS,
        },
    )

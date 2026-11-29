import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q
from django.core.validators import MinValueValidator


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING_PAYMENT = "PENDING_PAYMENT", "Pending payment"
        CONFIRMED = "CONFIRMED", "Confirmed"
        CHECKED_IN = "CHECKED_IN", "Checked in"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"
        EXPIRED = "EXPIRED", "Expired"
        NO_SHOW = "NO_SHOW", "No show"

    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="bookings")
    hotel = models.ForeignKey("hotels.Hotel", on_delete=models.PROTECT, related_name="bookings")
    check_in = models.DateField()
    check_out = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING_PAYMENT)
    adults = models.PositiveSmallIntegerField(default=1)
    children = models.PositiveSmallIntegerField(default=0)
    special_requests = models.TextField(blank=True)
    subtotal = models.DecimalField(max_digits=14, decimal_places=0, default=0)
    discount = models.ForeignKey("hotels.Discount", on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name="bookings")
    discount_code = models.CharField(max_length=40, blank=True)
    discount_amount = models.DecimalField(max_digits=14, decimal_places=0, default=0)
    total_amount = models.DecimalField(max_digits=14, decimal_places=0, default=0)
    payment_deadline = models.DateTimeField(null=True, blank=True)
    cancellation_reason = models.TextField(blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def nights(self):
        return (self.check_out - self.check_in).days

    def clean(self):
        if self.check_out <= self.check_in:
            raise ValidationError({"check_out": "Check-out must be after check-in."})
        if self.discount_amount > self.subtotal:
            raise ValidationError({"discount_amount": "Discount cannot exceed subtotal."})
        if self.discount_id and self.discount.hotel_id and self.discount.hotel_id != self.hotel_id:
            raise ValidationError({"discount": "This discount belongs to another hotel."})

    def __str__(self):
        return f"{self.reference} - {self.hotel}"


class BookingItem(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="items")
    room_type = models.ForeignKey("rooms.RoomType", on_delete=models.PROTECT, related_name="booking_items")
    room_type_name = models.CharField(max_length=120)  # Name snapshot for old invoices
    quantity = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    nights = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=14, decimal_places=0, validators=[MinValueValidator(0)])
    line_total = models.DecimalField(max_digits=14, decimal_places=0, validators=[MinValueValidator(0)])

    class Meta:
        unique_together = ("booking", "room_type")

    def clean(self):
        if self.booking_id and self.room_type_id and self.booking.hotel_id != self.room_type.hotel_id:
            raise ValidationError("Room type must belong to the same hotel as the booking.")
        if self.booking_id and self.nights != self.booking.nights:
            raise ValidationError({"nights": "Nights must match the booking stay."})
        if self.line_total != self.unit_price * self.quantity * self.nights:
            raise ValidationError({"line_total": "Check quantity, nights and unit price."})

    def __str__(self):
        return f"{self.room_type_name} x {self.quantity}"


class BookingHistory(models.Model):
    class Action(models.TextChoices):
        STATUS_CHANGED = "STATUS_CHANGED", "Status changed"
        CANCELLATION = "CANCELLATION", "Cancellation"
        PAYMENT_EXPIRED = "PAYMENT_EXPIRED", "Payment expired"
        CHECK_IN = "CHECK_IN", "Check-in"
        CHECK_OUT = "CHECK_OUT", "Check-out"
        NO_SHOW = "NO_SHOW", "No-show"

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="history")
    old_status = models.CharField(max_length=20, choices=Booking.Status.choices, blank=True)
    new_status = models.CharField(max_length=20, choices=Booking.Status.choices, blank=True)
    action = models.CharField(max_length=20, choices=Action.choices)
    note = models.TextField(blank=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                   related_name="booking_history_changes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

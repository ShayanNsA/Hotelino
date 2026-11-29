from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class Review(models.Model):
    booking = models.OneToOneField("booking.Booking", on_delete=models.PROTECT, related_name="review")
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="reviews")
    hotel = models.ForeignKey("hotels.Hotel", on_delete=models.PROTECT, related_name="reviews")
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    title = models.CharField(max_length=120, blank=True)
    comment = models.TextField(blank=True)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def clean(self):
        if self.booking_id:
            if self.booking.status != self.booking.Status.COMPLETED:
                raise ValidationError("Only completed bookings can be reviewed.")
            if self.customer_id and self.customer_id != self.booking.customer_id:
                raise ValidationError({"customer": "Customer must match the booking."})
            if self.hotel_id and self.hotel_id != self.booking.hotel_id:
                raise ValidationError({"hotel": "Hotel must match the booking."})

    def __str__(self):
        return f"{self.hotel} - {self.rating}/5"


class Favorite(models.Model):
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favorites")
    hotel = models.ForeignKey("hotels.Hotel", on_delete=models.CASCADE, related_name="favorited_by")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("customer", "hotel")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.customer} - {self.hotel}"

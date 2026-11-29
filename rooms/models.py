from django.conf import settings
from django.db import models
from django.db.models import F, Q
from django.core.validators import MinValueValidator


class RoomTypeTemplate(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class RoomType(models.Model):
    class ApprovalStatus(models.TextChoices):
        PENDING = "PENDING", "Pending review"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    hotel = models.ForeignKey("hotels.Hotel", on_delete=models.CASCADE, related_name="room_types")
    template = models.ForeignKey(RoomTypeTemplate, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name="hotel_room_types")
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    capacity = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1)])
    total_rooms = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    base_price = models.DecimalField(max_digits=14, decimal_places=0, validators=[MinValueValidator(0)])
    bed_configuration = models.CharField(max_length=160, blank=True)
    area_sqm = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    amenities = models.ManyToManyField("hotels.Amenity", through="rooms.RoomTypeAmenity", blank=True)
    approval_status = models.CharField(max_length=8, choices=ApprovalStatus.choices, default=ApprovalStatus.PENDING)
    is_active = models.BooleanField(default=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name="reviewed_room_types")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_note = models.TextField(blank=True)
    rejection_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("hotel", "name")

    @property
    def is_bookable(self):
        return self.is_active and self.approval_status == self.ApprovalStatus.APPROVED

    def __str__(self):
        return f"{self.hotel} - {self.name}"


class RoomTypeAmenity(models.Model):
    room_type = models.ForeignKey(RoomType, on_delete=models.CASCADE, related_name="amenity_links")
    amenity = models.ForeignKey("hotels.Amenity", on_delete=models.PROTECT, related_name="room_links")

    class Meta:
        unique_together = ("room_type", "amenity")


class RoomImage(models.Model):
    room_type = models.ForeignKey(RoomType, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="rooms/%Y/%m/")
    sort_order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.room_type}"


class RoomInventory(models.Model):
    room_type = models.ForeignKey(RoomType, on_delete=models.CASCADE, related_name="daily_inventory")
    date = models.DateField()
    total_units = models.PositiveSmallIntegerField()
    reserved_units = models.PositiveSmallIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("room_type", "date")
        constraints = [models.CheckConstraint(condition=Q(reserved_units__lte=F("total_units")),
                                               name="reserved_not_above_total")]
        ordering = ["date"]

    @property
    def available_units(self):
        return self.total_units - self.reserved_units

    def __str__(self):
        return f"{self.room_type} - {self.date}"

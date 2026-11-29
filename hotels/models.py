from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils.text import slugify
from uuid import uuid4

class City(models.Model):
    name = models.CharField(max_length=100)
    province = models.CharField(max_length=100)

    class Meta:
        unique_together = ("name", "province",)

    def __str__(self):
        return f"{self.name}, {self.province}"

class Hotel(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"
        SUSPENDED = "SUSPENDED", "Suspended"

    class StarRating(models.IntegerChoices):
        ONE = 1, "1 star"
        TWO = 2, "2 stars"
        THREE = 3, "3 stars"
        FOUR = 4, "4 stars"
        FIVE = 5, "5 stars"
    name = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    city = models.ForeignKey("hotels.City", on_delete=models.PROTECT, related_name="hotels")
    address = models.TextField()
    description = models.TextField(blank=True)
    phone_number = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    star_rating = models.PositiveSmallIntegerField(choices=StarRating.choices, null=True, blank=True)
    check_in_time = models.TimeField(null=True, blank=True)
    check_out_time = models.TimeField(null=True, blank=True)
    amenities = models.ManyToManyField("hotels.Amenity", through="hotels.HotelAmenity", blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        self.slug = self.slug or f"{slugify(self.name, allow_unicode=True)}-{uuid4().hex[:6]}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class HotelMembership(models.Model):
    class Role(models.TextChoices):
        OWNER = "OWNER", "Owner"
        MANAGER = "MANAGER", "Manager"
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="hotel_memberships")
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="memberships")
    role = models.CharField(max_length=10, choices=Role.choices)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "hotel")


class HotelRegistrationRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        NEEDS_CHANGES = "NEEDS_CHANGES", "Needs changes"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="hotel_requests")
    hotel_name = models.CharField(max_length=180)
    city = models.ForeignKey(City, on_delete=models.PROTECT, related_name="hotel_requests")
    address = models.TextField()
    phone_number = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.PENDING)
    review_note = models.TextField(blank=True)
    rejection_reason = models.TextField(blank=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviewed_hotel_requests")
    hotel = models.OneToOneField(Hotel, on_delete=models.SET_NULL, null=True, blank=True, related_name="registration_request")
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)


class HotelImage(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="hotels/%Y/%m/")
    is_primary = models.BooleanField(default=False)
    sort_order = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

class Amenity(models.Model):
    class Category(models.TextChoices):
        HOTEL = "HOTEL", "Hotel"
        ROOM = "ROOM", "Room"
        BOTH = "BOTH", "Hotel and room"
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=5, choices=Category.choices, default=Category.BOTH)
    is_active = models.BooleanField(default=True)


class HotelAmenity(models.Model):
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name="amenity_links")
    amenity = models.ForeignKey(Amenity, on_delete=models.PROTECT, related_name="hotel_links")

    class Meta:
        unique_together = ("hotel", "amenity")

class Discount(models.Model):
    class DiscountType(models.TextChoices):
        PERCENTAGE = "PERCENTAGE", "Percentage"
        FIXED = "FIXED", "Fixed amount"
    hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, null=True, blank=True, related_name="discounts")
    code = models.CharField(max_length=40, unique=True)
    description = models.CharField(max_length=200, blank=True)
    discount_type = models.CharField(max_length=10, choices=DiscountType.choices)
    value = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0.01)])
    min_booking_amount = models.DecimalField(max_digits=14, decimal_places=0, default=0)
    max_discount_amount = models.DecimalField(max_digits=14, decimal_places=0, null=True, blank=True)
    usage_limit = models.PositiveIntegerField(null=True, blank=True)
    usage_count = models.PositiveIntegerField(default=0)
    per_user_limit = models.PositiveSmallIntegerField(null=True, blank=True)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_discounts")
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if self.ends_at <= self.starts_at:
            raise ValidationError({"ends_at": "End time must be after start time."})
        if self.discount_type == self.DiscountType.PERCENTAGE and self.value > 100:
            raise ValidationError({"value": "Percentage cannot exceed 100."})

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.code} ({self.hotel or 'Platform'})"

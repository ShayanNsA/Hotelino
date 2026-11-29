from django.contrib import admin

from .models import (
    City,
    Hotel,
    HotelImage,
    HotelMembership,
    HotelRegistrationRequest,
    Amenity,
    HotelAmenity,
    Discount,
)


admin.site.register(City)
admin.site.register(Hotel)
admin.site.register(HotelImage)
admin.site.register(HotelMembership)
admin.site.register(HotelRegistrationRequest)
admin.site.register(Amenity)
admin.site.register(HotelAmenity)
admin.site.register(Discount)
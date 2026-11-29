from django.contrib import admin

from .models import Booking, BookingItem, BookingHistory


admin.site.register(Booking)
admin.site.register(BookingItem)
admin.site.register(BookingHistory)
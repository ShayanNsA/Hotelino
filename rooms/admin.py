from django.contrib import admin

from .models import (
    RoomTypeTemplate,
    RoomType,
    RoomImage,
    RoomTypeAmenity,
    RoomInventory,
)


admin.site.register(RoomTypeTemplate)
admin.site.register(RoomType)
admin.site.register(RoomImage)
admin.site.register(RoomTypeAmenity)
admin.site.register(RoomInventory)
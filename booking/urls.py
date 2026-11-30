from django.urls import path
from . import views

app_name = "booking"

urlpatterns = [
    path(
        "<int:hotel_id>/new/",
        views.booking_create,
        name="create",
    ),
    path(
        "<int:booking_id>/payment/",
        views.demo_payment,
        name="payment",
    ),
    path(
        "<int:booking_id>/success/",
        views.booking_success,
        name="success",
    ),
]
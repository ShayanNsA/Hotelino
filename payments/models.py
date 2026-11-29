from django.db import models
from django.core.validators import MinValueValidator


class PaymentTransaction(models.Model):
    class TransactionType(models.TextChoices):
        PAYMENT = "PAYMENT", "Payment"
        REFUND = "REFUND", "Refund"

    class Status(models.TextChoices):
        INITIATED = "INITIATED", "Initiated"
        PENDING = "PENDING", "Pending"
        SUCCESS = "SUCCESS", "Successful"
        FAILED = "FAILED", "Failed"
        CANCELLED = "CANCELLED", "Cancelled"

    booking = models.ForeignKey("booking.Booking", on_delete=models.PROTECT, related_name="transactions")
    transaction_type = models.CharField(max_length=8, choices=TransactionType.choices, default=TransactionType.PAYMENT)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.INITIATED)
    gateway = models.CharField(max_length=40)
    amount = models.DecimalField(max_digits=14, decimal_places=0, validators=[MinValueValidator(1)])
    currency = models.CharField(max_length=3, default="IRR")
    gateway_reference = models.CharField(max_length=150, unique=True, null=True, blank=True)
    gateway_transaction_id = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.transaction_type} - {self.amount} ({self.status})"

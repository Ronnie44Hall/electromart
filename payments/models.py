from django.db import models
from django.conf import settings
from products.models import Product
import uuid
from django.contrib.auth.models import User


User = settings.AUTH_USER_MODEL


def generate_transaction_id():
    """Generate a unique transaction ID for payments"""
    return uuid.uuid4().hex


class Order(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Processing', 'Processing'),
        ('Shipped', 'Shipped'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE,blank=True, null=True)
    reference = models.CharField(max_length=100, unique=True, blank=True, null=True)
    full_name = models.CharField(max_length=255)
    email = models.EmailField()
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField()
    total = models.DecimalField(max_digits=10, decimal_places=2)
    paid = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.reference:
            # Generate a unique order reference like ORD-20251031-UUID
            self.reference = f"ORD-{uuid.uuid4().hex[:10].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order {self.reference or self.id} - {self.user.username}"



class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE,related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def line_total(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"


class Payment(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    order = models.ForeignKey('Order', related_name='payments', on_delete=models.CASCADE)
    mpesa_checkout_request_id = models.CharField(max_length=128, blank=True, null=True)
    merchant_request_id = models.CharField(max_length=128, blank=True, null=True)
    phone_number = models.CharField(max_length=30)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        """Automatically mark the order as paid when payment succeeds."""
        super().save(*args, **kwargs)
        if self.status == 'success':
            self.order.paid = True
        elif self.status == 'failed':
            self.order.paid = False
        self.order.save()

    def __str__(self):
        return f"Payment {self.id} - {self.status}"
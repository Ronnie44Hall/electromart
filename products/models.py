import os
from django.db import models
from django.db.models.signals import pre_save
from django.dispatch import receiver


# -------------------------------
# Category Model
# -------------------------------
class Category(models.Model):
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True, null=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='subcategories'
    )

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


# -------------------------------
# Product Model
# -------------------------------
class Product(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    quantity = models.PositiveIntegerField(default=0)
    available = models.BooleanField(default=True)
    category = models.ForeignKey(
        'Category',
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name

    def formatted_price(self):
        """Return price in readable KES format."""
        return f"KES {self.price:,.2f}"


# -------------------------------
# Signals
# -------------------------------
@receiver(pre_save, sender=Product)
def update_availability_on_save(sender, instance, **kwargs):
    """
    Automatically set product availability based on quantity.
    """
    instance.available = instance.quantity > 0

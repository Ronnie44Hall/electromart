from django.contrib import admin
from .models import Category, Product

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'display_price', 'available', 'quantity')
    list_filter = ('available', 'category')
    search_fields = ('name', 'description')

    def display_price(self, obj):
        """Display formatted price with Ksh and commas."""
        return f"Ksh {obj.price:,.2f}"
    display_price.short_description = "Price"

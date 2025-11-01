import os
import django

# ✅ Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from products.models import Product

def update_product_availability():
    products = Product.objects.all()
    updated_count = 0
    disabled = 0

    for product in products:
        if product.quantity == 0 and product.available:
            product.available = False
            product.save()
            disabled += 1
            print(f"❌ Marked unavailable: {product.name}")
        elif product.quantity > 0 and not product.available:
            product.available = True
            product.save()
            updated_count += 1
            print(f"✅ Marked available: {product.name}")

    print("\n🔄 Update complete.")
    print(f" - {disabled} product(s) marked unavailable.")
    print(f" - {updated_count} product(s) marked available.")

if __name__ == "__main__":
    update_product_availability()

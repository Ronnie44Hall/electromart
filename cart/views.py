from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from products.models import Product
from .models import Cart, CartItem

def get_cart(request):
    """Retrieve the current user's or guest's cart."""
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        cart, created = Cart.objects.get_or_create(session_key=session_key, user=None)
    return cart


def cart_view(request):
    cart = get_cart(request)
    cart_items = CartItem.objects.filter(cart=cart)
    total_price = sum(item.product.price * item.quantity for item in cart_items)

    if request.method == "POST":
        product_id = request.POST.get("product_id")
        action = request.POST.get("action")
        quantity = request.POST.get("quantity")

        product = get_object_or_404(Product, id=product_id)
        cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)

        if action == "increase":
            cart_item.quantity += 1
        elif action == "decrease" and cart_item.quantity > 1:
            cart_item.quantity -= 1
        elif action == "update" and quantity:
            cart_item.quantity = int(quantity)
        cart_item.save()

        return redirect("cart:cart_view")

    context = {
        "cart_items": cart_items,
        "total_price": total_price,
    }
    return render(request, "cart/cart_view.html", context)


def add_to_cart(request, product_id):
    cart = get_cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)

    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return redirect("cart:cart_view")


def remove_from_cart(request, item_id):
    cart = get_cart(request)
    cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
    cart_item.delete()
    return redirect("cart:cart_view")

def update_cart(request, product_id):
    cart = Cart(request)
    product = Product.objects.get(id=product_id)
    quantity = int(request.POST.get('quantity', 1))
    cart.add(product=product, quantity=quantity, update_quantity=True)
    return redirect('cart:cart_view')


from django.http import JsonResponse

def update_cart_ajax(request):
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        quantity = int(request.POST.get('quantity', 1))
        cart = request.session.get('cart', {})

        if quantity > 0:
            cart[product_id] = quantity
        else:
            cart.pop(product_id, None)

        request.session['cart'] = cart
        return JsonResponse({'success': True, 'quantity': quantity})
    return JsonResponse({'success': False}, status=400)

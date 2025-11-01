# cart/utils.py
from .models import Cart, CartItem

def get_or_create_session_cart(request):
    session_key = request.session.session_key or request.session.create()
    cart = Cart.objects.filter(session_key=session_key, user__isnull=True).first()
    if not cart:
        cart = Cart.objects.create(session_key=session_key)
    return cart

def get_or_create_user_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart

def merge_cart_after_login(request, user):
    """
    Move items from anonymous session cart to user's cart.
    If same product exists, sum quantities.
    """
    session_key = request.session.session_key
    if not session_key:
        return

    guest_cart = Cart.objects.filter(session_key=session_key, user__isnull=True).first()
    if not guest_cart:
        return

    user_cart = get_or_create_user_cart(user)
    for item in guest_cart.items.all():
        existing = user_cart.items.filter(product=item.product).first()
        if existing:
            existing.quantity += item.quantity
            existing.save()
        else:
            item.cart = user_cart
            item.save()
    # delete guest cart
    guest_cart.delete()

import uuid
import random
import threading
import time
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from cart.models import Cart, CartItem
from .models import Order, OrderItem, Payment
from django.http import JsonResponse

def _make_uuid():
    return uuid.uuid4().hex


@login_required
def checkout(request):
    """Handle checkout process — creates Order + Payment and simulates Mpesa."""
    cart = get_object_or_404(Cart, user=request.user)
    cart_items = CartItem.objects.filter(cart=cart)
    total_price = sum(item.product.price * item.quantity for item in cart_items)

    if request.method == "POST":
        full_name = request.POST.get("full_name")
        email = request.POST.get("email")
        phone_number = request.POST.get("phone_number")
        address = request.POST.get("address")

        # Create the order
        order = Order.objects.create(
            user=request.user,
            full_name=full_name,
            email=email,
            phone_number=phone_number,
            address=address,
            total=total_price,
            status="Pending",
        )

        # Move cart items into order
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price,
            )

        # Clear the cart
        cart_items.delete()

        # Create payment record
        payment = Payment.objects.create(
            user=request.user,
            order=order,
            phone_number=phone_number,
            amount=total_price,
            status="pending",
        )

        # Simulate Mpesa payment asynchronously
        threading.Thread(target=_simulate_mpesa_payment, args=(payment.id,)).start()

        return redirect("payments:payment_pending", payment_id=payment.id)

    return render(
        request,
        "payments/checkout.html",
        {"cart_items": cart_items, "total": total_price},
    )


def _simulate_mpesa_payment(payment_id):
    """Automatically simulate M-Pesa callback after a few seconds."""
    time.sleep(random.randint(3, 7))  # simulate network delay
    payment = Payment.objects.get(id=payment_id)
    if payment.status != "pending":
        return

    outcome = random.choices(["success", "failed"], weights=[0.85, 0.15])[0]
    payment.status = outcome
    payment.merchant_request_id = f"MRC{random.randint(10000, 99999)}"
    payment.mpesa_checkout_request_id = f"CHK{random.randint(10000, 99999)}"
    payment.save()

    # Auto-update order if payment succeeded
    if outcome == "success":
        payment.order.paid = True
        payment.order.status = "Processing"
    elif outcome == "failed":
        payment.order.status = "Cancelled"
    payment.order.save()


@login_required
def payment_pending_view(request, payment_id):
    """Show payment pending page."""
    payment = get_object_or_404(Payment, id=payment_id, user=request.user)
    return render(request, "payments/payment_pending.html", {"payment": payment})


@login_required
def my_orders_view(request):
    """Display logged-in user's past orders and payment status."""
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "payments/my_orders.html", {"orders": orders})


@staff_member_required
def payment_history_view(request):
    """Show all simulated M-Pesa payments (for staff only)."""
    payments = Payment.objects.select_related("order", "order__user").order_by("-created_at")
    return render(request, "payments/payment_history.html", {"payments": payments})


@login_required
def order_detail(request, order_id):
    """Show details for one order."""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    items = order.items.all()
    for item in items:
        item.subtotal = item.quantity * item.price
    total = sum(item.subtotal for item in items)

    return render(
        request,
        "payments/order_detail.html",
        {"order": order, "items": items, "total": total},
    )


@login_required
def payment_status_api(request, payment_id):
    """Return JSON with current payment status for live updates."""
    try:
        payment = Payment.objects.get(id=payment_id, user=request.user)
        return JsonResponse({"status": payment.status})
    except Payment.DoesNotExist:
        return JsonResponse({"error": "Payment not found"}, status=404)

@login_required
def pending_payments_view(request):
    return render(request, "payments/pending_payments.html")
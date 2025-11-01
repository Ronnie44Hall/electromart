from django.urls import path
from django.shortcuts import render
from . import views

app_name = "payments"

urlpatterns = [
    path("checkout/", views.checkout, name="checkout"),
    path("pending/<int:payment_id>/", views.payment_pending_view, name="payment_pending"),
    path("my-orders/", views.my_orders_view, name="my_orders"),
    path("payment-history/", views.payment_history_view, name="payment_history"),
    path("order/<int:order_id>/", views.order_detail, name="order_detail"),
    path("success/", lambda req: render(req, "payments/payment_success.html"), name="payment_success"),
    path("failed/", lambda req: render(req, "payments/payment_failed.html"), name="payment_failed"),
    path('api/payment-status/<int:payment_id>/', views.payment_status_api, name='payment_status_api'),
    path("pending-payments/", views.pending_payments_view, name="pending_payments"),
]

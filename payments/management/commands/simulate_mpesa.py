from django.core.management.base import BaseCommand
from payments.models import Payment
import random

class Command(BaseCommand):
    help = "Simulate M-Pesa payments for testing"

    def add_arguments(self, parser):
        parser.add_argument('--count', type=int, default=1)

    def handle(self, *args, **options):
        count = options['count']
        pending = list(Payment.objects.filter(status='pending')[:count])

        if not pending:
            self.stdout.write("No pending payments to simulate.")
            return

        for payment in pending:
            outcome = random.choice(['success', 'failed'])
            payment.status = outcome
            payment.merchant_request_id = f"MRC{random.randint(10000, 99999)}"
            payment.mpesa_checkout_request_id = f"CHK{random.randint(10000, 99999)}"
            payment.save()

            # Auto-update order if payment succeeded
            if outcome == 'success':
                payment.order.paid = True
                payment.order.save()

            self.stdout.write(f"Payment {payment.id} -> {outcome}")

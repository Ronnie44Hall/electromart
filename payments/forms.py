from django import forms

class CheckoutForm(forms.Form):
    full_name = forms.CharField(max_length=100, label="Full Name")
    phone_number = forms.CharField(max_length=15, label="Phone Number")
    address = forms.CharField(widget=forms.Textarea, label="Shipping Address")
    payment_method = forms.ChoiceField(
        choices=[('mpesa', 'Mpesa')],
        widget=forms.RadioSelect,
        initial='mpesa',
        label="Payment Method"
    )

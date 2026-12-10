from django import forms
from orders.models import Order, Return


class CheckoutForm(forms.ModelForm):
    payment_method = forms.ChoiceField(
        choices=[
            ('RAZORPAY', 'Razorpay (Cards, NetBanking, Wallets)'),
            ('UPI', 'UPI ID (Google Pay, PhonePe, BHIM)'),
            ('QR_CODE', 'Scan & Pay QR Code'),
            ('COD', 'Cash On Delivery (Pay upon arrival)'),
        ],
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'})
    )
    upi_id = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. mobile@okhdfcbank or user@paytm'})
    )

    class Meta:
        model = Order
        fields = [
            'full_name', 'email', 'phone',
            'address_line1', 'address_line2',
            'city', 'state', 'pincode',
            'notes'
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'name@example.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '10-digit mobile number'}),
            'address_line1': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Flat, House no., Building, Street'}),
            'address_line2': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Area, Landmark (Optional)'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City / Town'}),
            'state': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'State'}),
            'pincode': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '6-digit PIN code'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Delivery instructions (Optional)'}),
        }


class ReturnRequestForm(forms.ModelForm):
    class Meta:
        model = Return
        fields = ['reason', 'refund_requested']
        widgets = {
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Please describe reason for return (e.g. Defective item, wrong size, item damaged)'}),
            'refund_requested': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

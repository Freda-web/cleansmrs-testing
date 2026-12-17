# myapp/forms.py
from django import forms

class PaymentForm(forms.Form):
    amount = forms.DecimalField(decimal_places=2)
    # You can also add more fields like card details if needed

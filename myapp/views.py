# myapp/views.py
import stripe
from django.conf import settings
from django.shortcuts import render, redirect
from .forms import PaymentForm
from django.http import JsonResponse

stripe.api_key = settings.STRIPE_TEST_SECRET_KEY

# Create Stripe Checkout Session
def create_checkout_session(request):
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            
            checkout_session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[
                    {
                        'price_data': {
                            'currency': 'usd',
                            'product_data': {
                                'name': 'Payment for Cleansmrs Service',
                            },
                            'unit_amount': int(amount * 100),
                        },
                        'quantity': 1,
                    },
                ],
                mode='payment',
                success_url=request.build_absolute_uri('/success/'),
                cancel_url=request.build_absolute_uri('/cancel/'),
            )
            return redirect(checkout_session.url)
    else:
        form = PaymentForm()

    return render(request, 'payment.html', {'form': form})

# Payment Success View
def payment_success(request):
    return render(request, 'success.html')

# Payment Cancel View
def payment_cancel(request):
    return render(request, 'cancel.html')

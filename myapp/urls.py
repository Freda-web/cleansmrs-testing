# myapp/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.create_checkout_session, name='payment'),  # Payment endpoint
    path('success/', views.payment_success, name='payment_success'),
    path('cancel/', views.payment_cancel, name='payment_cancel'),
]

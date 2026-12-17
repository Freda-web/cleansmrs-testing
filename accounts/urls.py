# urls.py
from django.urls import path
from .views import register, activate
from django.views.generic import TemplateView
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # Home page
    path('register/', views.register, name='register'),  # Registration page
    path('activate/<uidb64>/<token>/', views.activate, name='activate'),  # Activation URL pattern
    path('email_confirmation_sent/', views.email_confirmation_sent, name='email_confirmation_sent'),  # Confirmation page URL
    path('resend_confirmation/', views.resend_confirmation_email, name='resend_confirmation'),
    path('welcome/', views.welcome, name='welcome'),  # Welcome page
    path('signin/', views.signin, name='signin'),  # Sign-in URL
    path('logout/', views.logout_view, name='logout'),  # Sign-in URL
    
    path('get_csrftoken/', views.get_csrftoken, name='get_csrftoken'),
    path('delete_user/', views.delete_user, name='delete_user'),
    path('user/', views.fetch_user, name='fetch_user'),

    path('products/', views.product_list, name='product_list'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<str:product_name>/', views.cart_add, name='cart_add'),
    path('cart/remove/<str:product_name>/', views.cart_remove, name='cart_remove'),
    path('checkout/', views.checkout, name='checkout'),
    path('checkout-session/', views.create_checkout_session, name='create_checkout_session'),
]
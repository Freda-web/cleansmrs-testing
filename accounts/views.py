from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth import get_user_model, authenticate, login, logout
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.contrib.sites.shortcuts import get_current_site
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.shortcuts import render, redirect
from django.contrib import messages
from functools import wraps
from django.conf import settings
from django.db import IntegrityError
import stripe 
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.middleware.csrf import get_token
import time
import logging

from django.core.exceptions import ObjectDoesNotExist

from django.db import transaction

User = get_user_model()

# Set up logging
logger = logging.getLogger(__name__)


def get_csrftoken(request):
    logger.debug(f"Request method: {request.method}, User: {request.user}")
    # Ensure CSRF cookie is set
    csrf_token = get_token(request)
    logger.info(f"CSRF token generated: {csrf_token}")
    return JsonResponse({
        'status': 'success',
        'csrf_token': csrf_token,
        'csrftoken': request.COOKIES.get('csrftoken')
    }, status=200)

@csrf_exempt  # Use with caution
def logout_view(request):

    logger.debug(f"Request method: {request.method}, User: {request.user}")

    if request.method == 'POST':
        # Accessing query parameters from request.GET
        request_type = request.GET.get('type')
        if request_type == 'api':
            return logout_view_api(request)

    if request.method == 'POST':
        logout(request)
        messages.success(request, 'Logout successful!')
        return redirect('home')
    logout(request)
    return render(request, 'logout.html')  # Render a confirmation

@csrf_exempt  # Use with caution
def logout_view_api(request):
    
    logger.debug(f"Request method: {request.method}, User: {request.user}")
    
    if request.user.is_authenticated:
        if request.method == 'POST':
            logout(request)
            logger.info(f"Logout successful")

            return JsonResponse({
                'status': 'success',
                'message': f'Your account is logged out successfully.',
                'logout': True,
            }, status=200)
    else:
        logger.info(f"Account is not logged in, no session found")
        return JsonResponse({
            'status': 'error',
            'message': f'Account is not logged in, no session found.',
            'logout': False,
        }, status=202)

def redirect_authenticated_user(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            '''messages.info(request, 'You are already logged in.')'''
            messages.info(request, f'You are already logged in as {request.user.username}.')
            logger.info(f"Already logged in: {request.user.username}")
            '''time.sleep(6)'''
            return redirect('welcome')
        return view_func(request, *args, **kwargs)
    return wrapper

# Home Page View
def home(request):
    return render(request, 'home.html', {'account': request.user, 'is_authenticated': request.user.is_authenticated})

# Registration View
#@redirect_authenticated_user
@transaction.atomic
def register(request):

    logger.debug(f"Request method: {request.method}, User: {request.user}")

    if request.method == 'POST':
        # Accessing query parameters from request.GET
        request_type = request.GET.get('type')
        if request_type == 'api':
            return register_api(request)

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')

        # Validate required fields
        if not username or not password or not email:
            messages.error(request, 'Username, email, and password are required.')
            return redirect('register')

        # Check for existing username
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return redirect('register')

        # Check for existing email
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email is already associated with another account.')
            return redirect('register')

        # Create user in the database
        try:
            user = User.objects.create_user(username=username, password=password, email=email, is_active=True)
            messages.success(request, 'Registration successful!')
            
            # Send activation email (assuming this function is defined)
            '''send_activation_email(request, user)
            return render(request, 'email_confirmation_sent.html')'''
        
        except IntegrityError:
            messages.error(request, 'An error occurred while creating your account. Please try again.')
            return redirect('register')

    return render(request, 'register.html')

# Register API VIew
def register_api(request):
    logger.debug(f"Request method: {request.method}, User: {request.user}")
    
    if request.method == 'POST':
        try:
            # Accessing query parameters from request.GET
            email = request.GET.get('email')
            username = request.GET.get('username')
            password = request.GET.get('password')

            logger.debug(f"JSON data: username={username}, password={'*' * len(password) if password else None}")
            
            # Validate required fields
            if not username or not password or not email:
                logger.warning("Username, email, and password are required.")
                return JsonResponse({
                    'status': 'error',
                    'message': 'Username, email, and password are required.',
                    'registered': False,
                }, status=201) #400

            # Check for existing username
            if User.objects.filter(username=username).exists():
                logger.warning("Username already exists.")
                return JsonResponse({
                    'status': 'error',
                    'message': 'Username already exists.',
                    'registered': False,
                }, status=201) #400

            # Check for existing email
            if User.objects.filter(email=email).exists():
                logger.warning("Email is already associated with another account.")
                return JsonResponse({
                    'status': 'error',
                    'message': 'Email is already associated with another account.',
                    'registered': False,
                }, status=201) #400
            
            # Register user
            user = User.objects.create_user(username=username, password=password, email=email, is_active=True)

            user = authenticate(request, username=username, password=password)
            if user is not None:
               # login(request, user)
                #logger.info(f"Login successful: {user.username}")
                return JsonResponse({
                    'status': 'success',
                    'message': 'Registration successful!',
                    'registered': True,
                    'user': {
                        'username': user.username,
                        'email': user.email
                    }
                }, status=200)
            else:
                logger.warning(f"Registration/Auth failed for User: {username}")
                return JsonResponse({
                    'status': 'error',
                    'message': f"Registration/Auth failed for User: {username}",
                    'registered': False,
                }, status=201) #401
                
        except json.JSONDecodeError:
            logger.error("Invalid JSON format")
            return JsonResponse({
                'status': 'error',
                'message': 'Invalid JSON format.',
                'registered': False,
            }, status=400)
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return JsonResponse({
                'status': 'error',
                'message': 'An unexpected error occurred.',
                'registered': False,
            }, status=500)
    
    # Handle non-POST requests
    logger.warning("Invalid request method")
    return JsonResponse({
        'status': 'error',
        'message': 'Method not allowed. Use POST.',
        'registered': False,
    }, status=405)

# Email Activation View
def activate(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        login(request, user)
        messages.success(request, 'Your account has been activated!')
        return redirect('welcome')
    else:
        messages.error(request, 'Activation link is invalid or has expired.')
        return redirect('register')

# Resend Activation Email View
def resend_confirmation_email(request):
    if request.method == 'POST':
        email = request.POST.get('email')

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            messages.error(request, 'No account found with that email address.')
            return redirect('resend_confirmation_email')

        if user.is_active:
            messages.info(request, 'Your account is already active.')
            return redirect('signin')

        # Send activation email
        send_activation_email(request, user)
        messages.success(request, 'A new activation link has been sent to your email.')
        return redirect('home')

    return render(request, 'account/resend_confirmation.html')

# Send Activation Email Function
def send_activation_email(request, user):
    token = default_token_generator.make_token(user)
    uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
    activation_link = f'http://localhost:8000/activate/{uidb64}/{token}/'

    subject = "Activate your account"
    message = render_to_string('account/activation_email.html', {
        'user': user,
        'activation_link': activation_link
    })

    send_mail(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [user.email],
        fail_silently=False,
    )

# Sign-in View
#@redirect_authenticated_user
def signin(request):

    logger.debug(f"Request method: {request.method}, User: {request.user}")

    if request.method == 'POST':
        # Accessing query parameters from request.GET
        request_type = request.GET.get('type')
        if request_type == 'api':
            return signin_api(request)

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            #print(f"User {username} logged in successfully.")
            #render(request, 'account/signin.html', {'message': {'text': f"User {username} logged in successfully.", 'success': True}})
            messages.success(request, 'Login successful!')
            return redirect('welcome')  # Redirect to welcome page after successful login
        else:
            print(f"Authentication failed for user {username}.")
            logger.warning(f"Authentication failed for username: {username}")
            return render(request, 'account/signin.html', {'message': { 'text': 'Invalid username or password', 'error': True}})
    return render(request, 'account/signin.html')

# SignIn API VIew
def signin_api(request):
    logger.debug(f"Request method: {request.method}, User: {request.user}")
    
    '''if request.user.is_authenticated:
        logger.info(f"Already logged in: {request.user.username}")

        return JsonResponse({
            'status': 'success',
            'message': f'You are already logged in as {request.user.username}.',
            'login': True,
            'user': {
            'username': request.user.username,
            'email': request.user.email
            }
        }, status=200)'''
    
    if request.method == 'POST':
        try:
            # Accessing query parameters from request.GET
            username = request.GET.get('username')
            password = request.GET.get('password')

            logger.debug(f"JSON data: username={username}, password={'*' * len(password) if password else None}")
            
            # Validate input
            if not username or not password:
                logger.warning("Missing username or password")
                return JsonResponse({
                    'status': 'error',
                    'message': 'Missing username or password',
                    'login': False,
                }, status=201) #400
            
            # Authenticate user
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                logger.info(f"Login successful: {user.username}")
                return JsonResponse({
                    'status': 'success',
                    'message': 'Login successful!',
                    'login': True,
                    'user': {
                        'username': user.username,
                        'email': user.email
                    }
                }, status=200)
            else:
                logger.warning(f"Authentication failed for email: {username}")
                return JsonResponse({
                    'status': 'error',
                    'message': 'Invalid username or password.',
                    'login': False,
                }, status=201) #401
                
        except json.JSONDecodeError:
            logger.error("Invalid JSON format")
            return JsonResponse({
                'status': 'error',
                'message': 'Invalid JSON format.',
                'login': False,
            }, status=400)
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return JsonResponse({
                'status': 'error',
                'message': 'An unexpected error occurred.',
                'login': False,
            }, status=500)
    
    # Handle non-POST requests
    logger.warning("Invalid request method")
    return JsonResponse({
        'status': 'error',
        'message': 'Method not allowed. Use POST.',
        'login': False,
    }, status=405)

# Welcome Page View
def welcome(request):
    return render(request, 'account/welcome.html', {'account': request.user, 'is_authenticated': request.user.is_authenticated })

# Products List View
def product_list(request):
    if request.method == 'GET':
        # Accessing query parameters from request.GET
        request_type = request.GET.get('type')
        if request_type == 'api':
            return product_list_api(request)

    return render(request, 'account/product.html', {'account': request.user})


# Products List View
def product_list_api(request):

    products = [
    {'code': 'AF-GSM400', 'name': 'AF-GSM400 Intelligent IoT 2GY Transmission Protocol DTU Gateway', 'price': 100, 'status': 'Available'}, 
    {'code': 'Filtering Efficiency', 'name': 'Exceptional Filtering Efficiency for 868MHz RFID and EU IoT Devices', 'price': 200, 'status': 'Available'}, 
    {'code': 'Next Gen Adapter', 'name': 'Next Gen Power Adapter', 'price': 400, 'status': 'Available'},
    {'code': 'Raspberry Pi', 'name': 'Raspberry Pi', 'price': 500, 'status': 'Available'}
    ]

    if request.method == 'GET':
        try:
            if request.user.is_authenticated or not request.user.is_authenticated:
                 #logger.info(f"Already logged in: {request.user.username}")
                
                product_id = request.GET.get('product_id')
                product = next((p for p in products if p['code'] == product_id), None) if product_id else products
    
                return JsonResponse({
                'status': 'success',
                'message': f'Fetching product list as ({request.user.username if request.user.is_authenticated else 'Guest'}) is successful.',
                'fetched': True,
                'products': product,
                'user': {
                'username': request.user.username if request.user.is_authenticated else 'Guest',
                'email': request.user.email if request.user.is_authenticated else 'Guest@example.com'
                }
                }, status=200)
            else:
                logger.warning(f"Authentication failed for email: {request.user.username}")
                return JsonResponse({
                    'status': 'error',
                    'message': 'No Active user session to query product list',
                    'fetched': False,
                }, status=202) #401
       
        except json.JSONDecodeError:
            logger.error("Invalid JSON format")
            return JsonResponse({
                'status': 'error',
                'message': 'Invalid JSON format.',
                'fetched': False,
            }, status=400)
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return JsonResponse({
                'status': 'error',
                'message': f"An unexpected error occurred: {str(e)}.",
                'fetched': False,
            }, status=500)
    
    # Handle non-POST requests
    logger.warning("Invalid request method")
    return JsonResponse({
        'status': 'error',
        'message': 'Method not allowed. Use GET.',
        'fetched': False,
    }, status=405)


# Cart Functionality
cart = []

def cart_view(request):
    total_price = sum(item['price'] * item['quantity'] for item in cart)
    return render(request, 'cart.html', {'cart_items': cart, 'total_price': total_price, 'account': request.user, 'is_authenticated': request.user.is_authenticated })
  
def cart_add(request, product_name):
    prices = {'AF-GSM400': 100, 'Filtering Efficiency': 200, 'Next Gen Adapter': 400, 'Raspberry Pi': 500}
    for item in cart:
        if item['name'] == product_name:
            item['quantity'] += 1
            return redirect('cart')
    cart.append({'name': product_name, 'price': prices[product_name], 'quantity': 1})
    return redirect('cart')

def cart_remove(request, product_name):
    global cart
    cart = [item for item in cart if item['name'] != product_name]
    return redirect('cart')

def email_confirmation_sent(request):
    return render(request, 'account/email_confirmation_sent.html')  # Ensure the template path exists

def checkout(request):
    return render(request, 'stripe.html')

@csrf_exempt
def create_checkout_session(request):
    stripe.api_key = 'sk_test_REDACTED'

    try:
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[
                {
                    'price_data': {
                        'currency': 'usd',
                        'product_data': {
                            'name': 'Cart Items',
                        },
                        'unit_amount': int(request.POST.get('total_price', 0)) * 100,
                    },
                    'quantity': 1,
                },
            ],
            mode='payment',
            success_url='http://127.0.0.1:8000/success/',
            cancel_url='http://127.0.0.1:8000/cancel/',
        )
        return JsonResponse({'id': session.id})
    except Exception as e:
        return JsonResponse({'error': str(e)})
    
@csrf_exempt  # Use with caution
def delete_user(request):
    if request.method == 'DELETE':
        # Accessing query parameters from request.GET
        request_type = request.GET.get('type')
        if request_type == 'api':
            try:
                # Accessing query parameters from request.GET
                username = request.GET.get('username')
                user = User.objects.get(username=username)
                user.delete()
                #print(f"User '{username}' has been deleted.")
                return JsonResponse({
                'status': 'success',
                'message': f"User ({username}) has been deleted.",
                'deleted': True,
                'user': {
                'username': username,
                }
                }, status=200)
                '''except ObjectDoesNotExist:
                #print(f"User '{username}' does not exist.")
                logger.error(f"User '{username}' does not exist.")
                return JsonResponse({
                'status': 'error',
                'message': f"User ({username}) does not exist.",
                'deleted': False,
                }, status=202)'''
            except json.JSONDecodeError:
                logger.error("Invalid JSON format")
                return JsonResponse({
                'status': 'error',
                'message': 'Invalid JSON format.',
                'deleted': False,
                }, status=400)
            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}")
                return JsonResponse({
                'status': 'error',
                'message': 'An unexpected error occurred.',
                'deleted': False,
                }, status=500)

          # Handle non-DELETE requests
    logger.warning("Invalid request method")
    return JsonResponse({
    'status': 'error',
    'message': 'Method not allowed. Use DELETE.',
    'deleted': False,
    }, status=405)

    
@csrf_exempt  # Use with caution
def fetch_user(request):
    if request.method == 'GET':
        # Accessing query parameters from request.GET
        request_type = request.GET.get('type')
        if request_type == 'api':
            try:
                # Accessing query parameters from request.GET
                username = request.GET.get('username')
                user = User.objects.get(username=username)
                #user.delete()
                #print(f"User '{username}' has been deleted.")
                return JsonResponse({
                'status': 'success',
                'message': f"User ({user.username}) has been fetched.",
                'fetched': True,
                'user': {
                'username': user.username,
                'email': user.email,
                }
                }, status=200)
                '''except ObjectDoesNotExist:
                #print(f"User '{username}' does not exist.")
                logger.error(f"User '{username}' does not exist.")
                return JsonResponse({
                'status': 'error',
                'message': f"User ({username}) does not exist.",
                'fetched': False,
                }, status=202)'''
            except json.JSONDecodeError:
                logger.error("Invalid JSON format")
                return JsonResponse({
                'status': 'error',
                'message': 'Invalid JSON format.',
                'fetched': False,
                }, status=400)
            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}")
                return JsonResponse({
                'status': 'error',
                'message': 'An unexpected error occurred.',
                'fetched': False,
                }, status=500)

          # Handle non-DELETE requests
    logger.warning("Invalid request method")
    return JsonResponse({
    'status': 'error',
    'message': 'Method not allowed. Use GET.',
    'fetched': False,
    }, status=405)
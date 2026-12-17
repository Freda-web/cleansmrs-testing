import re
import pytest
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core import mail

CustomUser = get_user_model()

@pytest.fixture
def valid_user_data():
    return {
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'testpassword123',
    }

@pytest.fixture
def test_products():
    return [
        'AF-GSM400 Intelligent IoT 2GY Transmission Protocol DTU Gateway',
        'Exceptional Filtering Efficiency for 868MHz RFID and EU IoT Devices',
        'Next Gen Power Adapter',
        'Raspberry Pi'
    ]

@pytest.mark.django_db
class TestRegistration:
    """Tests for user registration functionality"""
    
    def test_register_view(self, client):
        """Test registration page loads correctly"""
        response = client.get(reverse('register'), follow=True)
        assert response.status_code == 200
        assert "Register" in str(response.content)

    def test_successful_registration(self, client, valid_user_data):
        """Test valid registration creates user"""
        response = client.post(reverse('register'), data=valid_user_data, follow=True)
        assert response.status_code == 200  # Should be code success
        assert "Registration successful!" in str(response.content)
        assert CustomUser.objects.filter(username='testuser').exists()

    @pytest.mark.parametrize("field,value,expected_error", [
        ('username', '', "Username, email, and password are required."),
        ('email', 'invalid', "Enter a valid email address."),
        ('password', 'weak', "Password is too weak.")
    ])
    def test_invalid_registration(self, client, valid_user_data, field, value, expected_error):
        """Test registration with invalid data"""
        test_data = valid_user_data.copy()
        test_data[field] = value
        response = client.post(reverse('register'), data=test_data, follow=True)
        assert response.status_code == 200
        assert expected_error in str(response.content)

@pytest.mark.django_db
class TestLogin:
    """Tests for user login functionality"""
    
    @pytest.fixture
    def test_user(self):
        return CustomUser.objects.create_user(
            username='testuser',
            password='TestPass123!',
            is_active=True
        )

    def test_login_view(self, client):
        """Test login page loads correctly"""
        response = client.get(reverse('signin'))
        assert response.status_code == 200
        assert "Sign In" in str(response.content)

    def test_successful_login(self, client, test_user):
        """Test valid login credentials"""
        response = client.post(reverse('signin'), {
            'username': 'testuser',
            'password': 'TestPass123!'
        }, follow=True)
        assert response.status_code == 200
        assert "Welcome" in str(response.content)

    @pytest.mark.parametrize("credentials,expected_error", [
        ({'username': 'wrong', 'password': 'TestPass123!'}, "Invalid username or password"),
        ({'username': 'testuser', 'password': 'wrong'}, "Invalid username or password"),
    ])
    def test_invalid_login(self, client, test_user, credentials, expected_error):
        """Test login with invalid credentials"""
        response = client.post(reverse('signin'), credentials, follow=True)
        assert response.status_code == 200
        assert expected_error in str(response.content)

@pytest.mark.django_db
class TestPasswordValidation:
    """Tests for password validation rules"""
    
    @pytest.mark.parametrize("password,valid,expected_error", [
        ('test', False, "Password length is minimum of 8 characters and maximum of 20 characters long."),
        ('testwithlongpasswordthanexpectednow', False, "Password length is minimum of 8 characters and maximum of 20 characters long."),
        ('12345', False, "Password is too weak."),
        ('abcde', False, "Password is too weak."),
        ('testuser', False, "Username can't be same as password."),
        ('testpassword123', True, None),
    ])
    def test_password_strength(self, client, password, valid, expected_error):
        """Test password strength requirements"""
        response = client.post(reverse('register'), {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': password
        }, follow=True)
        user_exists = CustomUser.objects.filter(username='testuser').exists()
        assert user_exists == valid
        if not valid:
            assert expected_error in str(response.content)

    @pytest.mark.parametrize("password,valid", [
        ('1234567', False),    # 7 chars (1 below min)
        ('12345678', True),    # 8 chars (exact min)
        ('12345678910', True),    # 11 chars (between boundary min)
        ('12345678901234567890', True),   # 20 chars (exact max)
        ('123456789012345678901', False)  # 21 chars (1 above max)
    ])
    def test_password_length_boundaries(self, client, password, valid):
        """Test password length boundary values"""
        response = client.post(reverse('register'), {
            'username': f'user_{len(password)}',
            'email': f'user_{len(password)}@example.com',
            'password': password,
            'password2': password
        }, follow=True)
        assert CustomUser.objects.filter(username=f'user_{len(password)}').exists() == valid

@pytest.mark.django_db
class TestUserWorkflow:
    """Integration tests for complete user workflow"""
    
    def test_complete_user_workflow(self, client, test_products):
        """Test registration → login → products → logout"""
        # Registration
        reg_response = client.post(reverse('register'), {
            'username': 'workflowuser',
            'email': 'workflow@example.com',
            'password': 'WorkflowPass123!',
            'password2': 'WorkflowPass123!'
        }, follow=True)
        assert reg_response.status_code == 200
        assert CustomUser.objects.filter(username='workflowuser').exists()

        # Login
        login_response = client.post(reverse('signin'), {
            'username': 'workflowuser',
            'password': 'WorkflowPass123!'
        }, follow=True)
        assert login_response.status_code == 200
        assert "Welcome" in str(login_response.content)

        # Product Access
        product_response = client.get(reverse('product_list'))
        assert product_response.status_code == 200
        for product in test_products:
            assert product in str(product_response.content)

        # Logout
        logout_response = client.post(reverse('logout'), follow=True)
        assert logout_response.status_code == 200
        assert "_auth_user_id" not in client.session
        
#Test Product Validation

@pytest.fixture
def test_user():
    """Fixture to create a test user"""
    return CustomUser.objects.create_user(
        username='testuser',
        password='testpassword123'
    )

@pytest.fixture
def test_products():
    """Fixture with test product data"""
    return ['AF-GSM400', 'Raspberry Pi']

@pytest.fixture
def cart_page_elements():
    """Fixture with expected cart page elements"""
    return [
        'Proceed to Checkout',
        'Your Cart',
        'Quantity'
    ]

@pytest.mark.django_db
class TestCheckoutProcess:
    """Tests for checkout functionality"""
    
    def test_empty_cart_redirect(self, client):
        """Verify empty cart redirects to cart page"""
        response = client.get(reverse('checkout'))
        assert response.status_code == 302
        assert reverse('cart') in response.url

@pytest.mark.django_db
class TestProductValidation:
    """Tests for product validation"""
    
    def test_invalid_product_not_displayed(self, client):
        """Ensure products with invalid prices aren't displayed"""
        response = client.get(reverse('product_list'))
        content = str(response.content)
        assert "Invalid Product" not in content
        assert "$-100" not in content

@pytest.mark.django_db
class TestCartFunctionality:
    """Tests for cart operations"""
    
    def test_cart_persistence(self, client, test_user):
        """Verify cart contents persist after logout/login"""
        # Login and add product
        client.login(username='testuser', password='testpassword123')
        client.get(reverse('cart_add', kwargs={'product_name': 'AF-GSM400'}))
        
        # Logout and login
        client.logout()
        client.login(username='testuser', password='testpassword123')
        
        # Verify cart contents
        response = client.get(reverse('cart'), follow=True)
        assert response.status_code == 200
        assert 'AF-GSM400' in str(response.content)

    def test_add_single_product(self, client, test_user, cart_page_elements):
        """Verify single product can be added to cart"""
        client.login(username='testuser', password='testpassword123')
        client.get(reverse('cart_add', kwargs={'product_name': 'AF-GSM400'}))
        
        response = client.get(reverse('cart'), follow=True)
        content = str(response.content)
        
        assert response.status_code == 200
        assert 'AF-GSM400' in content
        for element in cart_page_elements:
            assert element in content

    @pytest.mark.parametrize("products", [
        ['AF-GSM400'],
        ['AF-GSM400', 'Raspberry Pi'],
    ])
    def test_add_products_to_cart(self, client, test_user, cart_page_elements, products):
        """Verify multiple products can be added to cart"""
        client.login(username='testuser', password='testpassword123')
        
        for product in products:
            client.get(reverse('cart_add', kwargs={'product_name': product}))
        
        response = client.get(reverse('cart'), follow=True)
        content = str(response.content)
        
        assert response.status_code == 200
        for product in products:
            assert product in content
        for element in cart_page_elements:
            assert element in content
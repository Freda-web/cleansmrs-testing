import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
settings = __import__('mysite.settings', fromlist=[''])
import django
django.setup()

import re
from django.test import TestCase, override_settings
from django.urls import reverse
import pytest
from accounts.models import CustomUser
from django.contrib import messages


class RegistrationTests(TestCase):
    
    def test_register_view(self):
        """
        Unit Testing: Smoke Test/Health Check Test/Status Code Test/Accessibility Test
        This test checks if the registration page is loading correctly.
        """
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Register")
    
    def test_register_form_account_created(self):
        """
        Unit Testing:
        This test validates the registration form submission with valid data.
        Ensures that the form submission works and the user account is created.
        """
        username = 'testuser'
        form_data = {
            'username': username,
            'email': 'testuser@example.com',
            'password': 'testpassword123',
        }
        response = self.client.post(reverse('register'), data=form_data)
        self.assertEqual(response.status_code, 200) # check status code after post
        self.assertContains(response, "Registration successful!") # Check if registration successful message is shown
        # Verify new user was created
        self.assertTrue(CustomUser.objects.filter(username=username).exists()) # Check if user with username truly existed after post for registration

    def test_register_form_submission_field_empty(self):
        """
        Unit Testing:
        This test verifies that the system handles invalid data (password mismatch) correctly.
        """
        #Create a post request to create new user you can make any field empty and see if it fails
        form_data = {
            'username': 'testuser',
            'email': 'testuser@example.com',
            'password': '',
        }
        response = self.client.post(reverse('register'), data=form_data, follow=True)
        self.assertEqual(response.status_code, 200) # check status code after post
        messages_list = list(messages.get_messages(response.wsgi_request))
        self.assertEqual(str(messages_list[0]), "Username, email, and password are required.")


class SignInTests(TestCase):
    
    def test_login_view(self):
        """
        Unit Testing: Smoke Test/Health Check Test/Status Code Test/Accessibility Test
        This test checks if the Login page is loading correctly.
        """
        response = self.client.get(reverse('signin'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sign In")
    
    def test_signin_form_login_success(self):
        """
        Unit Testing:
        This test validates the sign-in form submission with valid credentials.
        Verifies the works properly to the welcome page.
        """
        CustomUser.objects.create_user(username='testuser', password='password123', is_active=True)
        # Create a post request to create new user with username if valid or invalid and see if it fails
        form_data = {
            'username': 'testuser',
            'password': 'password123',
        }
        response = self.client.post(reverse('signin'), data=form_data, follow=True)
        self.assertEqual(response.status_code, 200)  # Redirect Login to Welcome Page and check status code after follow
        self.assertTrue(CustomUser.objects.filter(username='testuser').exists())
        user = CustomUser.objects.get(username='testuser')
        self.assertTrue(user.is_active)  # Check is Active
        self.assertContains(response, "Welcome")  # Check if welcome page is loaded
        self.assertContains(response, "Login successful!") # Check if Login successful message is shown

    def test_signin_form_submission_valid_redirect(self):
        """
        Unit Testing:
        This test validates the sign-in form submission with valid credentials.
        Verifies the redirection to the welcome page.
        """
        CustomUser.objects.create_user(username='testuser', password='password123')
        form_data = {
            'username': 'testuser',
            'password': 'password123',
        }
        response = self.client.post(reverse('signin'), data=form_data)
        self.assertRedirects(response, reverse('welcome'))

    
    def test_signin_form_submission_invalid_credentials(self):
        """
        Unit Testing:
        This test validates the behavior of the system with invalid credentials.
        Verifies that an error message is shown.
        """
        form_data = {
            'username': 'testuser',
            'password': 'wrongpassword123',
        }
        response = self.client.post(reverse('signin'), data=form_data)
        self.assertContains(response, "Invalid username or password")
        
 
class AccountAuthNegativeTests(TestCase):
    def test_register_form_submission_username_exist(self):
        """
        Unit Testing:
        Test verified that the system handles already existing usernames correctly.
        This test checks if the system prevents duplicate usernames during registration.
        """
        username = 'testuser'
        #Create the user first before testing
        CustomUser.objects.create_user(username=username, email='testuser@example.com', password='password123')
        #Create a post request to create same user and see if it fails
        form_data = {
            'username': username,
            'email': 'testuser@example.com',
            'password': 'testpassword123',
        }
        response = self.client.post(reverse('register'), data=form_data, follow=True)
        self.assertEqual(response.status_code, 200) # check status code after post
        messages_list = list(messages.get_messages(response.wsgi_request))
        self.assertEqual(str(messages_list[0]), "Username already exists.")
        # Verify if user with username truly existed
        self.assertTrue(CustomUser.objects.filter(username=username).exists())
        
    def test_register_form_submission_email_exist(self):
        """
        Unit Testing:
        Test verified that the system handles already existing email correctly.
        This test checks if the system prevents duplicate email addresses during registration.
        """
        email = 'testuser@example.com'
        #Create the user first before testing
        CustomUser.objects.create_user(username='testuser1', email=email, password='password123')
        #Create a post request to create same user and see if it fails
        form_data = {
            'username': 'testuser',
            'email': email,
            'password': 'testpassword123',
        }
        response = self.client.post(reverse('register'), data=form_data, follow=True)
        self.assertEqual(response.status_code, 200) # check status code after post
        messages_list = list(messages.get_messages(response.wsgi_request))
        self.assertEqual(str(messages_list[0]), "Email is already associated with another account.")
        # Verify if user with email truly existed
        self.assertTrue(CustomUser.objects.filter(email=email).exists())
        
    def test_login_form_for_non_existing_username(self):
        """
        Unit Testing:
        This test verifies that the system handles invalid data (non-existing username) correctly.
        This test checks if the system prevents login with a non-existing username and giving users hint if they username is not found on system.
        """
        username = 'nonexistentuser'
        form_data = {
            'username': username,
            'password': 'password123',
        }
        response = self.client.post(reverse('signin'), data=form_data)
        self.assertEqual(response.status_code, 200)  # check status code after post
        self.assertFalse(CustomUser.objects.filter(username=username).exists()) # Check if user with username truly existed
        self.assertContains(response, "Account with Username does not exist.") # Check if Account with Username does not exist message is shown
        
    def test_login_form_account_not_active(self):
        """
        Unit Testing:
        This test verifies that the system handles invalid data (non-active account) correctly.
        This test checks if the system prevents login with a non-active account and giving users hint if they account is not active/suspended.
        """
        username = 'inactiveuser'
        form_data = {
            'username': username,
            'password': 'password123',
        }
        CustomUser.objects.create_user(username=username, password='password123', is_active=False) # Create non-active user first
        
        response = self.client.post(reverse('signin'), data=form_data)
        self.assertEqual(response.status_code, 200)  # check status code after post
        self.assertTrue(CustomUser.objects.filter(username=username).exists()) # Check if user with username truly existed
        user = CustomUser.objects.get(username=username)
        self.assertFalse(user.is_active)  # Check is Active
        self.assertContains(response, "Account is suspended.") # Check if Account is suspended message is shown
        
class TestPassword(TestCase):
    def test_register_username_same_as_password(self):
        """
        Unit Testing:
        Check if username is same as password
        This test checks if the system prevents registration with the same username and password.
        """
       
        username = 'testuser'
        email = 'testuser@example.com'
        password = 'testuser'  # Same as username
        
        is_username_same_as_password = username == password
        
        form_data = {
            'username': username,
            'email': email,
            'password': password,
        }
        response = self.client.post(reverse('register'), data=form_data)
        self.assertEqual(response.status_code, 200) # check status code after post
        if not is_username_same_as_password: # Check if username is same as password
            self.assertContains(response, "Registration successful!")
            # Verify that the new user account created with the username
            self.assertTrue(CustomUser.objects.filter(username=username).exists()) # Confirm no account with the username is created
        else:
            self.assertContains(response, "Username can't be same as password.") # Check if error message is shown
            # Verify that the new user account did not create with wrong email
            self.assertFalse(CustomUser.objects.filter(username=username).exists()) # Confirm no account with the email exist
        
    def test_register_weak_password(self):
        """
        Unit Testing:
        Check if password is weak
        This test checks if the system prevents registration with a weak password.
        """
       
        username = 'testuser'
        email = 'testuser@example.com'
        password = '12345' # Weak password or abcde
        
        is_password_weak = password == '12345' or password == 'abcde'
        
        form_data = {
            'username': username,
            'email': email,
            'password': password,
        }
        response = self.client.post(reverse('register'), data=form_data)
        self.assertEqual(response.status_code, 200) # check status code after post
        if not is_password_weak: # Check if password is weak
            self.assertContains(response, "Registration successful!")
            # Verify that the new user account created with the username
            self.assertTrue(CustomUser.objects.filter(username=username).exists()) # Confirm no account with the username is created
        else:
            self.assertContains(response, "Password is too weak.") # Check if error message is shown
            # Verify that the new user account did not create with wrong email
            self.assertFalse(CustomUser.objects.filter(username=username).exists()) # Confirm no account with the email exist

    def test_register_password_length(self):
        """
        Unit Testing:
        Check if password length is less than 8 characters or greater than 20
        This test checks if the system prevents registration with a password that is too short or too long.
        """
       
        username = 'testuser'
        email = 'testuser@example.com'
        password = '12345' # Password length less than 8 characters or greater than 20
        
        is_password_length_abnormal = len(password) < 8 or len(password) > 20
        
        form_data = {
            'username': username,
            'email': email,
            'password': password,
        }
        response = self.client.post(reverse('register'), data=form_data)
        self.assertEqual(response.status_code, 200) # check status code after post
        if not is_password_length_abnormal: # Check if password is too short or too long
            self.assertContains(response, "Registration successful!")
            # Verify that the new user account created with the username
            self.assertTrue(CustomUser.objects.filter(username=username).exists()) # Confirm no account with the username is created
        else:
            self.assertContains(response, "Password length is minimum of 8 characters and maximum of 20 characters long.") # Check if error message is shown
            # Verify that the new user account did not create with wrong email
            self.assertFalse(CustomUser.objects.filter(username=username).exists()) # Confirm no account with the email exist
            
     
class RegExpTests(TestCase):
    
    def test_register_regex_validation_for_email(self):
        """
        Unit Testing:
        Email Validation for Registration against regex
        This test checks if the email field in the registration form is validated correctly.
        """
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$' # Email regex pattern
        
        username = 'testuser'
        email = 'testuser@example-email-invalid' # Invalid email format
        
        is_valid_email = re.fullmatch(email_regex, email)
        # Create a post request to create new user with email if valid or invalid and see if it fails
        form_data = {
            'username': username,
            'email': email,
            'password': 'testpassword123',
        }
        response = self.client.post(reverse('register'), data=form_data)
        self.assertEqual(response.status_code, 200) # check status code after post
        if is_valid_email: # Check if email matches regex
            self.assertContains(response, "Registration successful!")
            # Verify that the new user account created with the email
            self.assertTrue(CustomUser.objects.filter(email=email).exists()) # Confirm no account with the email exist
        else:
            self.assertContains(response, "Enter a valid email address.") # Check if error message is shown
            # Verify that the new user account did not create with wrong email
            self.assertFalse(CustomUser.objects.filter(email=email).exists()) # Confirm no account with the email exist
        
    def test_register_regex_validation_for_username(self):
        """
        Unit Testing:
        Username Validation for Registration against regex
        This test checks if the username field in the registration form is validated correctly.
        """
        # Regex pattern for username validation
        USERNAME_REGEX = r'^[a-zA-Z0-9_]{4,20}$'  # 4-20 chars, alphanumeric + underscore
        # Create a post request to create new user with username if valid or invalid and see if it fails
        username = 'test user'  # Invalid username with spaces
        email = 'testuser@example.com'
        
        is_valid_username = re.fullmatch(USERNAME_REGEX, username)
        # Create a post request to create new user with username if valid or invalid and see if it fails
        form_data = {
            'username': username,
            'email': email,
            'password': 'testpassword123',
        }
        response = self.client.post(reverse('register'), data=form_data)
        self.assertEqual(response.status_code, 200) # check status code after post
        if is_valid_username: # Check if username matches regex
            self.assertContains(response, "Registration successful!")
            # Verify that the new user account created with the username
            self.assertTrue(CustomUser.objects.filter(username=username).exists()) # Confirm account with the username is created
            
        else:
            self.assertContains(response, "Enter a valid username.") # Check if registration successful message is shown
            # Verify that the new user account did not create with wrong username pattern
            self.assertFalse(CustomUser.objects.filter(username=username).exists()) # Confirm no account with the username exist
    
    def test_login_regex_validation_for_username(self):
        """
        Unit Testing:
        Username Validation for Login against regex
        This test checks if the username field in the Login form is validated correctly.
        """
        # Regex pattern for username validation
        USERNAME_REGEX = r'^[a-zA-Z0-9_]{4,20}$'  # 4-20 chars, alphanumeric + underscore
        
        username = 'test user'  # Invalid username with spaces
        password = 'password123'
        
        is_valid_username = re.fullmatch(USERNAME_REGEX, username)
        # Create a post request to create new user with username if valid or invalid and see if it fails
        
        CustomUser.objects.create_user(username=username, password=password, is_active=True) # Create an active user first
        
        form_data = {
            'username': username,
            'password': password,
        }
        response = self.client.post(reverse('signin'), data=form_data, follow=True)
        self.assertEqual(response.status_code, 200) # check status code after post
        if is_valid_username: # Check if username matches regex
            self.assertContains(response, "Login successful!")
            # Verify that the new user account created with the username
            self.assertTrue(CustomUser.objects.filter(username=username).exists()) # Confirm account with the username is created
            
        else:
            self.assertContains(response, "Enter a valid username.") # Check if error message is shown
            # Verify that the new user account did not create with wrong username pattern
            self.assertFalse(CustomUser.objects.filter(username=username).exists()) # Confirm no account with the username exist
    


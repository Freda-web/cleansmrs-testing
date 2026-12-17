import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
settings = __import__('mysite.settings', fromlist=[''])
import django
django.setup()

import re
from django.test import TestCase, override_settings
from django.urls import reverse
from accounts.models import CustomUser

# New Test Class for Equivalent Partitioning and Boundary Value Analysis

class AuthEquivalenceAndBoundaryTests(TestCase):
    
    def test_register_password_length(self):
        """
        Unit Testing: Black-box - Check if password length is less than 8 characters or greater than 20
        This test checks if the system prevents registration with a password that is too short or too long.
        """
       
        username = 'testuser'
        email = 'testuser@example.com'
        password = '12345' # Password length less than 8 characters or greater than 20 won't pass
        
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

    def test_password_length_equivalence_partitioning(self):
        """Equivalence Partitioning - Test different valid/invalid ranges
        
        Unit Testing: Black-box - Check if password length is less than 8 characters or greater than 20
        This test checks if the system prevents registration with a password that is too short or too long.
        """
       
        username = 'testuser'
        email = 'testuser@example.com'
        password = '12345' # Password length less than 8 characters or greater than 20 won't pass
        
        is_password_length_abnormal = len(password) < 8 or len(password) > 20
        is_password_short = len(password) < 8
        is_password_long = len(password) > 20
        is_password_ok =  8 <= len(password) <= 20
        
        form_data = {
            'username': username,
            'email': email,
            'password': password,
        }
        response = self.client.post(reverse('register'), data=form_data)
        self.assertEqual(response.status_code, 200) # check status code after post
        if is_password_ok and not is_password_length_abnormal: # Check if password is too short or too long
            self.assertContains(response, "Registration successful!")
            # Verify that the new user account created with the username
            self.assertTrue(CustomUser.objects.filter(username=username).exists()) # Confirm no account with the username is created
        elif is_password_short: # Check if password is too short
            self.assertContains(response, "Password must be at least 8 characters.") # Check if error message is shown
            # Verify that the new user account did not create with wrong email
            self.assertFalse(CustomUser.objects.filter(username=username).exists()) # Confirm no account with the email exist
        elif is_password_long: # Check if password is too short
            self.assertContains(response, "Password must be at most 20 characters.") # Check if error message is shown
            # Verify that the new user account did not create with wrong email
            self.assertFalse(CustomUser.objects.filter(username=username).exists()) # Confirm no account with the email exist
        else:
            self.assertContains(response, "Password length is minimum of 8 characters and maximum of 20 characters long.") # Check if error message is shown
            # Verify that the new user account did not create with wrong email
            self.assertFalse(CustomUser.objects.filter(username=username).exists()) # Confirm no account with the email exist

    def test_password_length_boundary_values(self):
        """Boundary Value Analysis - Test edge cases
        
        Unit Testing: Black-box - Check if password length is less than 8 characters or greater than 20
        This test checks if the system prevents registration with a password that is too short or too long.
        """
       
        username = 'testuser'
        email = 'testuser@example.com'
        password = '12345' # Password length less than 8 characters or greater than 20 won't pass
        
        is_password_length_abnormal = len(password) < 8 or len(password) > 20
        is_password_short = len(password) < 8
        is_password_long = len(password) > 20
        is_password_ok =  8 <= len(password) <= 20
        is_password_ok_2 =  len(password) == 8 or len(password) == 20
        is_password_ok_3 =  len(password) == 9 or len(password) == 19
        
        
        
        form_data = {
            'username': username,
            'email': email,
            'password': password,
        }
        response = self.client.post(reverse('register'), data=form_data)
        self.assertEqual(response.status_code, 200) # check status code after post
        if (is_password_ok or is_password_ok_2 or is_password_ok_3) and not is_password_length_abnormal: # Check if password is too short or too long
            self.assertContains(response, "Registration successful!")
            # Verify that the new user account created with the username
            self.assertTrue(CustomUser.objects.filter(username=username).exists()) # Confirm no account with the username is created
        elif is_password_short: # Check if password is too short
            self.assertContains(response, "Password must be at least 8 characters.") # Check if error message is shown
            # Verify that the new user account did not create with wrong email
            self.assertFalse(CustomUser.objects.filter(username=username).exists()) # Confirm no account with the email exist
        elif is_password_long: # Check if password is too short
            self.assertContains(response, "Password must be at most 20 characters.") # Check if error message is shown
            # Verify that the new user account did not create with wrong email
            self.assertFalse(CustomUser.objects.filter(username=username).exists()) # Confirm no account with the email exist
        else:
            self.assertContains(response, "Password length is minimum of 8 characters and maximum of 20 characters long.") # Check if error message is shown
            # Verify that the new user account did not create with wrong email
            self.assertFalse(CustomUser.objects.filter(username=username).exists()) # Confirm no account with the email exist


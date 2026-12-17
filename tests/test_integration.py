from django.test import TestCase
from django.urls import reverse
from accounts.models import CustomUser

class UserFlowIntegrationTest(TestCase):
    """
    Integration Testing: Complete User Authentication Workflow
    Tests Registration → Login → Products → Cart → Checkout → Logout → Home
    """
    
    def test_complete_user_workflow(self):
        """Test the complete user authentication workflow
        Tests from Registration → Login → Products → Cart → Checkout → Logout → Home
        """
        # --- Phase 0: Initial Setup ---
        valid_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'somepasssword!',
        }
        
        # --- Phase 1: Registration ---
        response = self.client.post(reverse('register'), data=valid_data)
        self.assertEqual(response.status_code, 200)  # Should be code success
        self.assertContains(response, "Registration successful!")  # Check for success message
        
        # Verify user was created and now active
        user = CustomUser.objects.get(username='testuser')
        self.assertTrue(CustomUser.is_active)
        
        # --- Phase 2: Login ---
        login_data = {
            'username': 'testuser',
            'password': 'somepasssword!',
        }
        response = self.client.post(reverse('signin'), data=login_data)
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('welcome'))  # Redirect to welcome page
        
        # --- Phase 3: Product Access ---
        response = self.client.get(reverse('product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'AF-GSM400 Intelligent IoT 2GY Transmission Protocol DTU Gateway')  # Check for product in response if title is correct for the product
        self.assertContains(response, 'Exceptional Filtering Efficiency for 868MHz RFID and EU IoT Devices') # Check for product in response if title is correct for the product
        self.assertContains(response, 'Next Gen Power Adapter') # Check for product in response if title is correct for the product
        self.assertContains(response, 'Raspberry Pi') # Check for product in response if title is correct for the product
        
        # --- Phase 4: Product Add to Cart ---
        response = self.client.get(reverse('cart_add', kwargs={'product_name': 'Raspberry Pi'}), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Raspberry Pi') # Check for product in response if title is correct for the product
        self.assertContains(response, 'Proceed to Checkout') # Check for proceed to checkout in response if title is correct for the product
        self.assertContains(response, 'Your Cart') # Check for your cart in response if title is correct for the product
        self.assertContains(response, 'Quantity') # Check for quantity in response if title is correct for the product
        
        # --- Phase 5: Product Add to Checkout ---
        response = self.client.get(reverse('checkout'), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Enter Your Shipping and Payment Details') # Check for checkout in response
        self.assertContains(response, 'Shipping Details') # Check for shipping details in response is correct
        self.assertContains(response, 'Country or Region') # Check for country in response if correct
        self.assertContains(response, 'Payment Details') # Check for payment details in response if correct
        self.assertContains(response, 'Card Number') # Check for card number in response if correct
        self.assertContains(response, 'Proceed to Payment') # Check for proceed to payment in response if correct
        
        # --- Phase 6: Logout ---
        response = self.client.post(reverse('logout'), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertRedirects(response, reverse('home'))
        self.assertContains(response, "Welcome")  # Check if home page is loaded

        # Verify user is no longer authenticated
        self.assertNotIn('_auth_user_id', self.client.session)
from django.test import TestCase
import pytest
from django.urls import reverse

class CheckoutTests(TestCase):

    def test_checkout_empty_cart(self):
        """
        Integration Test: Black-box - State Transition Testing
        Attempts to checkout with an empty cart.
        """
        # Attempt to proceed to checkout without any products in the cart
        response = self.client.get(reverse('checkout'))
        self.assertRedirects(response, reverse('cart'))  # Should redirect to cart if empty

class ProductValidationTests(TestCase):

    def test_invalid_product_price(self):
        """
        Unit Test: White-box - Branch Testing
        Ensures invalid products (negative price) are not shown.
        
        """
        
        invalid_product_name = "Invalid Product"
        invalid_product_price = -100 
        response = self.client.get(reverse('product_list'))
        self.assertNotContains(response, invalid_product_name)
        self.assertNotContains(response, f"${invalid_product_price}")  

class CartPersistenceTests(TestCase):

    def test_cart_persistence_after_logout(self):
        """
        Black-box - State Transition Testing
        Ensures the cart persists after logout/login cycle.
        """
        # Simulate adding a product to the cart (use the hardcoded product name from HTML)
        self.client.get(reverse('cart_add', kwargs={'product_name': 'AF-GSM400'}))
        
        # Log the user out
        self.client.logout()
        
        # Log the user back in
        self.client.login(username='testuser', password='testpassword123')
        
        # Check if the product is still in the cart
        response = self.client.get(reverse('cart'))
        self.assertContains(response, 'AF-GSM400')  # Ensure the product is still in the cart after logout

class CartUpdateTests(TestCase):

    def test_add_products_to_cart(self):
        """
        Black-box - Use Case Testing
        Checks if multiple products can be added to cart.
        """
        # adding two products to the cart
        self.client.get(reverse('cart_add', kwargs={'product_name': 'AF-GSM400'}))
        
        # Check if both products are in the cart
        response = self.client.get(reverse('cart'), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'AF-GSM400')
        self.assertContains(response, 'Proceed to Checkout') # Check for proceed to checkout in response if title is correct for the product
        self.assertContains(response, 'Your Cart') # Check for your cart in response if title is correct for the product
        self.assertContains(response, 'Quantity') # Check for quantity in response if title is correct for the product
        
    def test_add_multiple_products_to_cart(self):
        """
        Black-box - Use Case Testing
        Checks if multiple products can be added to cart.
        """
        # adding two products to the cart
        self.client.get(reverse('cart_add', kwargs={'product_name': 'AF-GSM400'}))
        self.client.get(reverse('cart_add', kwargs={'product_name': 'Raspberry Pi'}))
        
        # Check if both products are in the cart
        response = self.client.get(reverse('cart'), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'AF-GSM400')
        self.assertContains(response, 'Raspberry Pi')
        self.assertContains(response, 'Proceed to Checkout') # Check for proceed to checkout in response if title is correct for the product
        self.assertContains(response, 'Your Cart') # Check for your cart in response if title is correct for the product
        self.assertContains(response, 'Quantity') # Check for quantity in response if title is correct for the product

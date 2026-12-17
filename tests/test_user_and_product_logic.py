import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
settings = __import__('mysite.settings', fromlist=[''])
import django
django.setup()

from django.test import TestCase, override_settings
from django.urls import reverse
from accounts.models import CustomUser

class CustomUserTests(TestCase):
    
    def test_create_user(self):
        """
        Unit Testing: White-box - Statement Testing
        Verifying that the create_user method works as expected and the password is hashed correctly.
        """
        user = CustomUser.objects.create_user(username="testuser", password="testpassword123")
        self.assertEqual(user.username, "testuser")
        self.assertTrue(user.check_password("testpassword123"))

    
    def test_create_superuser(self):
        """
        Unit Testing: White-box - Branch Testing
        Verifying the create_superuser method to ensure the staff and superuser flags are set correctly.
        """
        superuser = CustomUser.objects.create_superuser(username="admin", password="adminpassword123")
        self.assertTrue(superuser.is_staff)
        self.assertTrue(superuser.is_superuser)


class ProductTests(TestCase):
    
    def test_product_listing(self):
        """
        Unit Testing: White-box - Path Testing
        Verifying the static products embedded in the HTML template.
        This test checks if the hardcoded products are correctly rendered in the product_list view.
        """
        response = self.client.get(reverse('product_list')) 
        self.assertEqual(response.status_code, 200)

        # Check for the presence of static product names in the response content
        self.assertContains(response, "AF-GSM400")
        self.assertContains(response, "Filtering Efficiency")
        self.assertContains(response, "Next Gen Power Adapter")
        self.assertContains(response, "Raspberry Pi")
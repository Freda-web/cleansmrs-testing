import unittest
import os
import sys
from HTMLTestRunner import HTMLTestRunner

# Add project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import all test classes
from tests.test_unit import RegistrationTests, SignInTests, AccountAuthNegativeTests, TestPassword, RegExpTests
from tests.test_integration import UserFlowIntegrationTest
from tests.test_bva_and_ep import AuthEquivalenceAndBoundaryTests
from tests.test_payment_and_cart_functionality import CheckoutTests, CartPersistenceTests, CartUpdateTests, ProductValidationTests
from tests.test_user_and_product_logic import CustomUserTests, ProductTests

def create_test_suite():
    """Create and configure the test suite"""
    test_cases = [
        RegistrationTests,
        SignInTests,
        AccountAuthNegativeTests,
        TestPassword,
        RegExpTests,
        UserFlowIntegrationTest,
        AuthEquivalenceAndBoundaryTests,
        CheckoutTests,
        CartPersistenceTests,
        CartUpdateTests,
        CustomUserTests,
        ProductTests,
        ProductValidationTests
    ]
    
    suite = unittest.TestSuite()
    loader = unittest.TestLoader()
    
    for test_case in test_cases:
        suite.addTests(loader.loadTestsFromTestCase(test_case))
    
    return suite

def generate_html_report(suite):
    """Generate HTML test report"""
    report_dir = 'unittest_report'
    os.makedirs(report_dir, exist_ok=True)
    
    # HTMLTestRunner needs the directory path, not file object
    runner = HTMLTestRunner(
        output=report_dir,  # Pass directory path instead of file object
        verbosity=2,
        title='CleanSmrs E-Commerce Unit Test Report',
        description='Automated UnitTest Results',
        report_name='unittest_report.html',  # Specify report filename
        tested_by='Automated test suite',
        #add_timestamp=True,  # Add timestamp to the report
        #template='template.html',  # Specify the template file
        
    )
    runner.run(suite)

    # Manually open the report in browser
    report_path = os.path.join(report_dir, 'unittest_report.html')
    import webbrowser
    webbrowser.open(report_path)

if __name__ == '__main__':
    # Create test suite
    test_suite = create_test_suite()
    
    # Generate and open HTML report
    generate_html_report(test_suite)
    
    print("Test execution completed. Report generated in unittest_report/ directory.")
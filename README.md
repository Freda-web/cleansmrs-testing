# CleanSMRs – E-commerce App with Automated Test Suites

**CleanSMRs** is a Django e-commerce web application (user registration and sign-in, product listing, shopping cart and Stripe checkout). This repository holds the application together with its automated test suites and results.

The application under test was supplied to my team; the testing work is the focus of this repository. Passwords, API keys and email credentials found in the original code have been replaced with `REDACTED` placeholders, and the original database has been removed.

## My part

I carried out the **security** and **user experience** reviews and wrote the **automated tests** (pytest and Django's test framework).

## Results

56 tests were run: **34 passed, 22 failed.**

| Source file | Tests | Passed | Failed |
|---|---|---|---|
| test/test_automated.py | 27 | 17 | 10 |
| tests/test_unit.py | 17 | 9 | 8 |
| tests/test_integration.py | 1 | 1 | 0 |
| tests/test_user_and_product_logic.py | 3 | 3 | 0 |
| tests/test_bva_and_ep.py | 3 | 0 | 3 |
| tests/test_payment_and_cart_functionality.py | 5 | 4 | 1 |

**The failures are deliberate findings, not broken tests.** The tests describe how the app should behave, and the app doesn't behave that way. Defects found include:

- Weak passwords and invalid email addresses are accepted at registration
- Password-length, username-equals-password and username format rules are not enforced
- The cart and session data persist after logout
- Checkout can be reached with an empty cart
- Stripe keys were hardcoded in the views and templates (found in the static code review)

## What's here

| Path | Contents |
|---|---|
| `accounts/`, `myapp/`, `mysite/` | The Django application |
| `test/test_automated.py` | Pytest suite: registration, login, password validation, user workflow, checkout, product validation, cart |
| `tests/` | Django test classes: unit, integration, boundary-value and equivalence-partition, payment and cart, user/product logic |
| `TestRunner/` | Script that runs the unit tests and produces an HTML report |
| `report.html`, `unittest_report/` | Saved results from the pytest and unit-test runs |

## Techniques used

Equivalence partitioning, boundary-value analysis, decision tables, state-transition and use-case testing, static code review, integration testing and API testing with Postman.

## Running it

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest test
pytest tests
```

Some tests are expected to fail (see Results). The unit-test runner in `TestRunner/` also needs `pip install htmltestrunner-rv`.

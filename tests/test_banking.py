"""Basic automated tests for the banking logic."""

import tempfile  # Import temporary-folder support for isolated test data.
import unittest  # Import Python's built-in testing framework.
from pathlib import Path  # Import Path to work with file paths.
import banking_core  # Import the banking logic module.
from banking_core import Bank, BankingError  # Import the bank class and expected error type.


class BankingTests(unittest.TestCase):  # Group related banking tests together.
    def setUp(self):  # Run before each test.
        self.temp_dir = tempfile.TemporaryDirectory()  # Create a temporary folder for test data.
        self.original_file = banking_core.DATA_FILE  # Remember the normal data file location.
        banking_core.DATA_FILE = Path(self.temp_dir.name) / "test_banking_data.json"  # Redirect tests to a temporary JSON file.
        self.bank = Bank()  # Create a fresh bank for this test.

    def tearDown(self):  # Run after each test.
        banking_core.DATA_FILE = self.original_file  # Restore the normal data file location.
        self.temp_dir.cleanup()  # Delete the temporary test folder.

    def create_customer(self, phone, name="Test Customer"):  # Create a reusable test customer.
        return self.bank.create_account(name, phone, f"{phone}@example.com", "1234", "5000")  # Register the test account.

    def test_create_account_and_opening_balance(self):  # Check account registration.
        account = self.create_customer("9876543210")  # Create a valid customer.
        self.assertEqual(account["balance"], 5000.0)  # Check the opening balance.
        self.assertEqual(len(account["account_number"]), 8)  # Check the account number length.

    def test_reject_duplicate_phone(self):  # Check duplicate phone number protection.
        self.create_customer("9876543210")  # Create the first account.
        with self.assertRaises(BankingError):  # Expect a banking validation error.
            self.create_customer("9876543210", "Another Customer")  # Try to reuse the same phone number.

    def test_deposit(self):  # Check deposit behaviour.
        self.create_customer("9876543210")  # Create a valid account.
        balance = self.bank.deposit("9876543210", "1000")  # Deposit one thousand rupees.
        self.assertEqual(balance, 6000.0)  # Check the updated balance.

    def test_withdrawal_keeps_minimum_balance(self):  # Check the minimum balance rule.
        self.create_customer("9876543210")  # Create a valid account with five thousand rupees.
        with self.assertRaises(BankingError):  # Expect a banking validation error.
            self.bank.withdraw("9876543210", "2500")  # This would leave less than the minimum balance.

    def test_transfer_between_accounts(self):  # Check transfer behaviour.
        self.create_customer("9876543210", "Sender Customer")  # Create the sender account.
        receiver = self.create_customer("9876543211", "Receiver Customer")  # Create the receiver account.
        sender_balance = self.bank.transfer("9876543210", receiver["account_number"], "1000")  # Transfer one thousand rupees.
        self.assertEqual(sender_balance, 4000.0)  # Check the sender's new balance.
        self.assertEqual(self.bank.get_account("9876543211")["balance"], 6000.0)  # Check the receiver's new balance.


if __name__ == "__main__":  # Check whether this test file is run directly.
    unittest.main()  # Run all tests in this file.

"""Automated unit tests for the banking & Paysa-style wallet simulator."""

import tempfile
import unittest
from pathlib import Path

import banking_core
from banking_core import Bank, BankingError


class BankingTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_file = banking_core.DATA_FILE
        banking_core.DATA_FILE = Path(self.temp_dir.name) / "test_banking_data.json"
        self.bank = Bank(seed_demo=False)

    def tearDown(self):
        banking_core.DATA_FILE = self.original_file
        self.temp_dir.cleanup()

    def create_customer(self, phone, name="Test Customer"):
        return self.bank.create_account(name, phone, f"{phone}@example.com", "1234", "5000")

    def test_demo_accounts_seeded_on_first_run(self):
        demo_bank = Bank(seed_demo=True)
        aarav = demo_bank.get_account("9876543210")
        priya = demo_bank.get_account("9876543211")
        self.assertEqual(aarav["balance"], 25000.0)
        self.assertEqual(priya["balance"], 15000.0)

    def test_create_account_and_opening_balance(self):
        account = self.create_customer("9876543210")
        self.assertEqual(account["balance"], 5000.0)
        self.assertEqual(len(account["account_number"]), 8)

    def test_reject_duplicate_phone(self):
        self.create_customer("9876543210")
        with self.assertRaises(BankingError):
            self.create_customer("9876543210", "Another Customer")

    def test_deposit_and_withdraw_rules(self):
        self.create_customer("9876543210")
        self.assertEqual(self.bank.deposit("9876543210", "1000"), 6000.0)
        with self.assertRaises(BankingError):
            self.bank.withdraw("9876543210", "3500")

    def test_transfer_between_accounts(self):
        self.create_customer("9876543210", "Sender")
        receiver = self.create_customer("9876543211", "Receiver")
        sender_bal = self.bank.transfer("9876543210", receiver["account_number"], "1000")
        self.assertEqual(sender_bal, 4000.0)
        self.assertEqual(self.bank.get_account("9876543211")["balance"], 6000.0)

    def test_upi_pay_bill_and_card_freeze(self):
        self.create_customer("9876543210", "Aarav")
        self.create_customer("9876543211", "Priya")
        res = self.bank.pay_by_upi("9876543210", "9876543211@paysa", "500")
        self.assertEqual(res["balance"], 4500.0)
        self.assertEqual(self.bank.get_account("9876543211")["balance"], 5500.0)

        bill_res = self.bank.pay_bill_or_recharge("9876543210", "Mobile Recharge", "9876543210", "299")
        self.assertEqual(bill_res["balance"], 4201.0)

        self.assertTrue(self.bank.toggle_card_freeze("9876543210"))
        with self.assertRaises(BankingError):
            self.bank.pay_by_upi("9876543210", "merchant@upi", "100")


if __name__ == "__main__":
    unittest.main()

"""Banking rules, Paysa-style wallet operations, and JSON storage for the educational banking simulator."""

import hashlib
import json
import re
import secrets
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

DATA_FILE = Path(__file__).with_name("banking_data.json")
MIN_OPENING_BALANCE = Decimal("3000.00")
MINIMUM_REMAINING_BALANCE = Decimal("3000.00")


class BankingError(Exception):
    pass


class Bank:
    def __init__(self, seed_demo=True):
        self.accounts = self.load_data()
        if seed_demo and not self.accounts:
            self.seed_demo_accounts()

    def load_data(self):
        if not DATA_FILE.exists():
            return {}
        try:
            with DATA_FILE.open("r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, dict):
                return {}
            accounts = {}
            for phone, account in data.items():
                if isinstance(account, dict) and "account_number" in account:
                    account.setdefault("upi_id", f"{phone}@paysa")
                    account.setdefault("card_frozen", False)
                    account.setdefault("cashpoints", 0)
                    account.setdefault("card_last4", account["account_number"][-4:])
                    accounts[phone] = account
            return accounts
        except (json.JSONDecodeError, OSError):
            return {}

    def save_data(self):
        with DATA_FILE.open("w", encoding="utf-8") as file:
            json.dump(self.accounts, file, indent=4)

    def seed_demo_accounts(self):
        """Creates two ready-to-use dummy accounts for instant Paysa-style testing."""
        demo_users = [
            ("Aarav Mehta", "9876543210", "aarav.demo@example.com", "1234", "25000.00"),
            ("Priya Sharma", "9876543211", "priya.demo@example.com", "4321", "15000.00"),
        ]
        for name, phone, email, pin, amount in demo_users:
            if phone not in self.accounts:
                acc = self.create_account(name, phone, email, pin, amount)
                acc["cashpoints"] = 250
        self.save_data()

    def hash_pin(self, pin):
        return hashlib.sha256(pin.encode("utf-8")).hexdigest()

    def parse_amount(self, value):
        try:
            amount = Decimal(str(value)).quantize(Decimal("0.01"))
        except (InvalidOperation, ValueError):
            raise BankingError("Please enter a valid amount.")
        if not amount.is_finite() or amount <= 0:
            raise BankingError("Amount must be greater than zero.")
        return amount

    def create_account(self, name, phone, email, pin, opening_amount):
        name = " ".join(name.strip().split()).title()
        phone = phone.strip()
        email = email.strip().lower()
        if len(name) < 2:
            raise BankingError("Please enter your full name.")
        if not re.fullmatch(r"[6-9]\d{9}", phone):
            raise BankingError("Enter a valid 10-digit Indian mobile number.")
        if phone in self.accounts:
            raise BankingError("This mobile number already has an account.")
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise BankingError("Enter a valid email address.")
        if not re.fullmatch(r"\d{4}", pin):
            raise BankingError("Your PIN must contain exactly 4 digits.")
        amount = self.parse_amount(opening_amount)
        if amount < MIN_OPENING_BALANCE:
            raise BankingError("The opening deposit must be at least ₹3,000.")
        account_number = self.generate_account_number()
        self.accounts[phone] = {
            "name": name,
            "phone": phone,
            "email": email,
            "pin_hash": self.hash_pin(pin),
            "account_number": account_number,
            "upi_id": f"{phone}@paysa",
            "card_last4": account_number[-4:],
            "card_frozen": False,
            "cashpoints": 0,
            "balance": float(amount),
            "transactions": [],
        }
        self.add_transaction(phone, "OPENING DEPOSIT", amount, "Initial account deposit")
        self.save_data()
        return self.accounts[phone]

    def generate_account_number(self):
        existing = {item["account_number"] for item in self.accounts.values()}
        while True:
            number = str(secrets.randbelow(90000000) + 10000000)
            if number not in existing:
                return number

    def authenticate(self, phone, pin):
        phone = phone.strip()
        account = self.accounts.get(phone)
        if account is None or account["pin_hash"] != self.hash_pin(pin):
            raise BankingError("Incorrect mobile number or PIN.")
        return True

    def create_demo_otp(self):
        return f"{secrets.randbelow(1000000):06d}"

    def get_account(self, phone):
        account = self.accounts.get(phone)
        if account is None:
            raise BankingError("Account not found.")
        return account

    def add_transaction(self, phone, transaction_type, amount, details):
        account = self.get_account(phone)
        account["transactions"].append({
            "date": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
            "type": transaction_type,
            "amount": float(amount),
            "details": details,
        })

    def _ensure_card_active(self, account):
        if account.get("card_frozen", False):
            raise BankingError("Your card/wallet is currently frozen. Unfreeze it under Cards & Limits.")

    def deposit(self, phone, value):
        amount = self.parse_amount(value)
        account = self.get_account(phone)
        account["balance"] = float(Decimal(str(account["balance"])) + amount)
        self.add_transaction(phone, "ADD MONEY", amount, "Added to Paysa Wallet (simulated)")
        self.save_data()
        return account["balance"]

    def withdraw(self, phone, value):
        amount = self.parse_amount(value)
        account = self.get_account(phone)
        self._ensure_card_active(account)
        new_balance = Decimal(str(account["balance"])) - amount
        if new_balance < MINIMUM_REMAINING_BALANCE:
            raise BankingError("Withdrawal not allowed. At least ₹3,000 must remain in the account.")
        account["balance"] = float(new_balance)
        self.add_transaction(phone, "WITHDRAWAL", amount, "Bank withdrawal (simulated)")
        self.save_data()
        return account["balance"]

    def transfer(self, sender_phone, receiver_account_number, value):
        amount = self.parse_amount(value)
        sender = self.get_account(sender_phone)
        self._ensure_card_active(sender)
        receiver = next(
            (item for item in self.accounts.values() if item["account_number"] == receiver_account_number),
            None,
        )
        if receiver is None:
            raise BankingError("The receiver account number was not found.")
        if receiver["phone"] == sender_phone:
            raise BankingError("You cannot transfer money to your own account.")
        sender_new_balance = Decimal(str(sender["balance"])) - amount
        if sender_new_balance < MINIMUM_REMAINING_BALANCE:
            raise BankingError("Insufficient balance. At least ₹3,000 must remain.")
        receiver_new_balance = Decimal(str(receiver["balance"])) + amount
        sender["balance"] = float(sender_new_balance)
        receiver["balance"] = float(receiver_new_balance)
        self.add_transaction(sender_phone, "TRANSFER SENT", amount, f"To A/C {receiver_account_number}")
        self.add_transaction(receiver["phone"], "TRANSFER RECEIVED", amount, f"From A/C {sender['account_number']}")
        self.save_data()
        return sender["balance"]

    # --- Paysa Style Operations ---
    def pay_by_upi(self, sender_phone, recipient_id, value, note="UPI Payment"):
        """Send money via UPI ID (e.g. 9876543211@paysa), 10-digit mobile, or external merchant UPI."""
        amount = self.parse_amount(value)
        sender = self.get_account(sender_phone)
        self._ensure_card_active(sender)
        target = recipient_id.strip().lower()
        if not target or ("@" not in target and not re.fullmatch(r"[6-9]\d{9}", target)):
            raise BankingError("Enter a valid UPI ID (e.g. name@upi) or 10-digit mobile number.")

        sender_new = Decimal(str(sender["balance"])) - amount
        if sender_new < MINIMUM_REMAINING_BALANCE:
            raise BankingError("Insufficient balance. At least ₹3,000 must remain.")

        receiver = next(
            (acc for acc in self.accounts.values() if acc["phone"] == target or acc.get("upi_id", "").lower() == target),
            None,
        )
        if receiver and receiver["phone"] == sender_phone:
            raise BankingError("Cannot send UPI payment to your own ID.")

        sender["balance"] = float(sender_new)
        earned_pts = max(1, int(amount // Decimal("50")))
        sender["cashpoints"] = int(sender.get("cashpoints", 0)) + earned_pts
        self.add_transaction(sender_phone, "UPI PAY", amount, f"To {target} ({note}) • +{earned_pts} CashPoints")

        if receiver:
            receiver["balance"] = float(Decimal(str(receiver["balance"])) + amount)
            self.add_transaction(receiver["phone"], "UPI RECEIVED", amount, f"From {sender['upi_id']} ({note})")

        self.save_data()
        return {"balance": sender["balance"], "cashpoints_earned": earned_pts}

    def pay_bill_or_recharge(self, phone, category, biller_or_number, value):
        """Pay Mobile Recharge, Electricity, DTH, Broadband, or FASTag bills (Paysa Bills)."""
        amount = self.parse_amount(value)
        account = self.get_account(phone)
        self._ensure_card_active(account)
        ref = str(biller_or_number or "").strip()
        if len(ref) < 4:
            raise BankingError("Enter a valid consumer/mobile/subscriber number.")
        new_balance = Decimal(str(account["balance"])) - amount
        if new_balance < MINIMUM_REMAINING_BALANCE:
            raise BankingError("Insufficient balance. At least ₹3,000 must remain.")
        account["balance"] = float(new_balance)
        earned_pts = max(2, int(amount // Decimal("40")))
        account["cashpoints"] = int(account.get("cashpoints", 0)) + earned_pts
        self.add_transaction(phone, f"BILL: {category.upper()}", amount, f"{ref} • +{earned_pts} CashPoints")
        self.save_data()
        return {"balance": account["balance"], "cashpoints_earned": earned_pts}

    def toggle_card_freeze(self, phone):
        account = self.get_account(phone)
        account["card_frozen"] = not account.get("card_frozen", False)
        status = "FROZEN" if account["card_frozen"] else "ACTIVE"
        self.add_transaction(phone, "CARD SECURITY", Decimal("0.00"), f"Virtual card status set to {status}")
        self.save_data()
        return account["card_frozen"]

    def redeem_cashpoints(self, phone):
        account = self.get_account(phone)
        pts = int(account.get("cashpoints", 0))
        if pts < 10:
            raise BankingError("You need at least 10 CashPoints to redeem.")
        rupees = Decimal(pts).quantize(Decimal("0.01"))
        account["balance"] = float(Decimal(str(account["balance"])) + rupees)
        account["cashpoints"] = 0
        self.add_transaction(phone, "REWARD REDEEMED", rupees, f"Redeemed {pts} CashPoints to Wallet")
        self.save_data()
        return account["balance"]

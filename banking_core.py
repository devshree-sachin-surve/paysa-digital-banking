"""Banking rules and JSON storage for the educational banking simulator."""

import json  # Import JSON tools to save and load account data.
import hashlib  # Import hashing tools so PINs are not stored as plain text.
import re  # Import regular expressions for simple input validation.
import secrets  # Import secure random values for account numbers and demo OTPs.
from datetime import datetime  # Import date and time for transaction records.
from pathlib import Path  # Import Path to manage the data file location.
from decimal import Decimal, InvalidOperation  # Import Decimal for accurate money calculations.

DATA_FILE = Path(__file__).with_name("banking_data.json")  # Store the data file beside this Python file.
MIN_OPENING_BALANCE = Decimal("3000.00")  # Set the minimum opening deposit for this demo.
MINIMUM_REMAINING_BALANCE = Decimal("3000.00")  # Set the minimum balance that must remain after withdrawal.


class BankingError(Exception):  # Create a special error type for banking problems.
    pass  # Use the normal exception behaviour.


class Bank:  # Create the class that manages customer accounts and transactions.
    def __init__(self):  # Run when a Bank object is created.
        self.accounts = self.load_data()  # Load saved accounts from the JSON file.

    def load_data(self):  # Read saved accounts from the JSON file.
        if not DATA_FILE.exists():  # Check whether the data file exists.
            return {}  # Start with an empty account collection if no file exists.
        try:  # Start safe file-reading error handling.
            with DATA_FILE.open("r", encoding="utf-8") as file:  # Open the JSON file for reading.
                data = json.load(file)  # Convert JSON text into Python data.
            if not isinstance(data, dict):  # Check that the top-level JSON value is a dictionary.
                return {}  # Use an empty account collection if the format is unexpected.
            accounts = {}  # Prepare a clean dictionary containing only account records.
            for phone, account in data.items():  # Check each saved entry one by one.
                if isinstance(account, dict) and "account_number" in account:  # Ignore notes and malformed entries.
                    accounts[phone] = account  # Keep valid account records unchanged.
            return accounts  # Return only valid account records.
        except (json.JSONDecodeError, OSError):  # Catch damaged or unreadable data files.
            return {}  # Start empty rather than crashing the application.

    def save_data(self):  # Save all accounts into the JSON file.
        with DATA_FILE.open("w", encoding="utf-8") as file:  # Open the JSON file for writing.
            json.dump(self.accounts, file, indent=4)  # Write readable JSON data.

    def hash_pin(self, pin):  # Convert a PIN into a one-way hash.
        return hashlib.sha256(pin.encode("utf-8")).hexdigest()  # Return the hashed PIN text.

    def parse_amount(self, value):  # Check and convert a money amount.
        try:  # Start safe number conversion.
            amount = Decimal(str(value)).quantize(Decimal("0.01"))  # Convert the amount to two decimal places.
        except (InvalidOperation, ValueError):  # Catch text that is not a valid number.
            raise BankingError("Please enter a valid amount.")  # Explain the amount error.
        if not amount.is_finite() or amount <= 0:  # Reject zero, negative, or non-finite amounts.
            raise BankingError("Amount must be greater than zero.")  # Explain the positive amount rule.
        return amount  # Return the checked amount.

    def create_account(self, name, phone, email, pin, opening_amount):  # Register a new customer.
        name = " ".join(name.strip().split()).title()  # Remove extra spaces and format the customer's name.
        phone = phone.strip()  # Remove spaces around the phone number.
        email = email.strip().lower()  # Clean and standardise the email address.
        if len(name) < 2:  # Check that the name is long enough.
            raise BankingError("Please enter your full name.")  # Explain the name problem.
        if not re.fullmatch(r"[6-9]\d{9}", phone):  # Check for a valid 10-digit Indian mobile number.
            raise BankingError("Enter a valid 10-digit Indian mobile number.")  # Explain the phone number rule.
        if phone in self.accounts:  # Check whether this phone number is already registered.
            raise BankingError("This mobile number already has an account.")  # Prevent duplicate registration.
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):  # Check the basic email format.
            raise BankingError("Enter a valid email address.")  # Explain the email rule.
        if not re.fullmatch(r"\d{4}", pin):  # Check that the PIN contains exactly four digits.
            raise BankingError("Your PIN must contain exactly 4 digits.")  # Explain the PIN rule.
        amount = self.parse_amount(opening_amount)  # Validate the opening deposit.
        if amount < MIN_OPENING_BALANCE:  # Check the minimum opening deposit.
            raise BankingError("The opening deposit must be at least ₹3,000.")  # Explain the minimum.
        account_number = self.generate_account_number()  # Create a unique account number.
        self.accounts[phone] = {"name": name, "phone": phone, "email": email, "pin_hash": self.hash_pin(pin), "account_number": account_number, "balance": float(amount), "transactions": []}  # Store the new account.
        self.add_transaction(phone, "OPENING DEPOSIT", amount, "Initial account deposit")  # Record the opening deposit.
        self.save_data()  # Save the new account.
        return self.accounts[phone]  # Return the new account details.

    def generate_account_number(self):  # Generate an account number that is not already used.
        existing = {item["account_number"] for item in self.accounts.values()}  # Collect existing account numbers.
        while True:  # Keep trying until a unique number is found.
            number = str(secrets.randbelow(90000000) + 10000000)  # Generate an eight-digit account number.
            if number not in existing:  # Check whether the number is unused.
                return number  # Return the unique number.

    def authenticate(self, phone, pin):  # Check the customer's login details.
        phone = phone.strip()  # Remove spaces around the phone number.
        account = self.accounts.get(phone)  # Find the account using the phone number.
        if account is None or account["pin_hash"] != self.hash_pin(pin):  # Check whether the account or PIN is incorrect.
            raise BankingError("Incorrect mobile number or PIN.")  # Reject the login.
        return True  # Confirm successful authentication.

    def create_demo_otp(self):  # Generate a six-digit OTP for demonstration.
        return f"{secrets.randbelow(1000000):06d}"  # Return a six-digit code with leading zeroes if needed.

    def get_account(self, phone):  # Find and return an account.
        account = self.accounts.get(phone)  # Look up the account by phone number.
        if account is None:  # Check whether the account exists.
            raise BankingError("Account not found.")  # Explain that the account is missing.
        return account  # Return the account dictionary.

    def add_transaction(self, phone, transaction_type, amount, details):  # Add a transaction to account history.
        account = self.get_account(phone)  # Find the customer's account.
        account["transactions"].append({"date": datetime.now().strftime("%d-%m-%Y %H:%M:%S"), "type": transaction_type, "amount": float(amount), "details": details})  # Store the transaction details.

    def deposit(self, phone, value):  # Add money to an account.
        amount = self.parse_amount(value)  # Validate the deposit amount.
        account = self.get_account(phone)  # Find the customer's account.
        account["balance"] = float(Decimal(str(account["balance"])) + amount)  # Add the deposit to the balance.
        self.add_transaction(phone, "DEPOSIT", amount, "Cash deposit (simulated)")  # Record the deposit.
        self.save_data()  # Save the updated balance and history.
        return account["balance"]  # Return the new balance.

    def withdraw(self, phone, value):  # Remove money from an account.
        amount = self.parse_amount(value)  # Validate the withdrawal amount.
        account = self.get_account(phone)  # Find the customer's account.
        new_balance = Decimal(str(account["balance"])) - amount  # Calculate the balance after withdrawal.
        if new_balance < MINIMUM_REMAINING_BALANCE:  # Check the minimum remaining balance rule.
            raise BankingError("Withdrawal not allowed. At least ₹3,000 must remain in the account.")  # Explain the minimum balance rule.
        account["balance"] = float(new_balance)  # Save the new balance.
        self.add_transaction(phone, "WITHDRAWAL", amount, "Cash withdrawal (simulated)")  # Record the withdrawal.
        self.save_data()  # Save the updated balance and history.
        return account["balance"]  # Return the new balance.

    def transfer(self, sender_phone, receiver_account_number, value):  # Move demo money between two registered accounts.
        amount = self.parse_amount(value)  # Validate the transfer amount.
        sender = self.get_account(sender_phone)  # Find the sender's account.
        receiver = next((item for item in self.accounts.values() if item["account_number"] == receiver_account_number), None)  # Find the receiver by account number.
        if receiver is None:  # Check whether the receiver exists.
            raise BankingError("The receiver account number was not found.")  # Explain the receiver error.
        if receiver["phone"] == sender_phone:  # Prevent transferring money to the same account.
            raise BankingError("You cannot transfer money to your own account.")  # Explain the self-transfer rule.
        sender_new_balance = Decimal(str(sender["balance"])) - amount  # Calculate the sender's new balance.
        if sender_new_balance < MINIMUM_REMAINING_BALANCE:  # Check the sender's minimum remaining balance.
            raise BankingError("Insufficient balance. At least ₹3,000 must remain.")  # Explain the balance rule.
        receiver_new_balance = Decimal(str(receiver["balance"])) + amount  # Calculate the receiver's new balance.
        sender["balance"] = float(sender_new_balance)  # Update the sender's balance.
        receiver["balance"] = float(receiver_new_balance)  # Update the receiver's balance.
        self.add_transaction(sender_phone, "TRANSFER SENT", amount, f"To account {receiver_account_number}")  # Record the sender transaction.
        self.add_transaction(receiver["phone"], "TRANSFER RECEIVED", amount, f"From account {sender['account_number']}")  # Record the receiver transaction.
        self.save_data()  # Save both account balances and transaction histories.
        return sender["balance"]  # Return the sender's updated balance.

"""Digital Banking Management System - educational banking simulator."""

import tkinter as tk  # Import Tkinter to build the graphical interface.
from tkinter import messagebox, simpledialog  # Import popup windows for messages and input.
from banking_core import Bank, BankingError  # Import the banking rules from a separate file.

BG = "#F2F6FC"  # Store the main window background colour.
NAVY = "#12345A"  # Store the dark blue colour used for headings and buttons.
GREEN = "#159B75"  # Store the green colour used for successful actions.
WHITE = "#FFFFFF"  # Store the white colour used for cards and text.


class BankingApp:  # Create the class that controls all application screens.
    def __init__(self, root):  # Run this method when the application starts.
        self.root = root  # Remember the main Tkinter window.
        self.bank = Bank()  # Create the banking manager and load saved accounts.
        self.current_phone = None  # Remember which customer is currently signed in.
        self.root.title("Digital Banking Management System")  # Set the window title.
        self.root.geometry("1050x700")  # Set the starting window size.
        self.root.minsize(850, 600)  # Prevent the window from becoming too small.
        self.root.configure(bg=BG)  # Set the main window background.
        self.show_welcome()  # Display the welcome screen first.

    def clear_screen(self):  # Remove all widgets from the current screen.
        for widget in self.root.winfo_children():  # Look at every widget in the window.
            widget.destroy()  # Remove the widget so a new screen can be displayed.

    def make_title(self, text):  # Create a reusable heading for screens.
        tk.Label(self.root, text=text, font=("Arial", 25, "bold"), bg=BG, fg=NAVY).pack(pady=25)  # Display the heading.

    def make_button(self, parent, text, command, colour=NAVY):  # Create a reusable button.
        return tk.Button(parent, text=text, command=command, width=25, height=2, bg=colour, fg=WHITE, activebackground=colour, activeforeground=WHITE, font=("Arial", 11, "bold"), relief="flat", cursor="hand2")  # Return the styled button.

    def make_entry(self, parent, label, show=None):  # Create a label and input box together.
        tk.Label(parent, text=label, font=("Arial", 11, "bold"), bg=BG, fg=NAVY).pack(anchor="w", pady=(10, 3))  # Display the input label.
        entry = tk.Entry(parent, width=36, font=("Arial", 12), show=show)  # Create the input box.
        entry.pack(ipady=7)  # Display the input box with comfortable height.
        return entry  # Give the input box back to the calling screen.

    def show_welcome(self):  # Display the first screen of the application.
        self.clear_screen()  # Clear any previous screen.
        tk.Label(self.root, text="DIGITAL BANK", font=("Arial", 34, "bold"), bg=BG, fg=NAVY).pack(pady=(115, 12))  # Display the bank name.
        tk.Label(self.root, text="Your Money, Your Control", font=("Arial", 15), bg=BG, fg="#526579").pack(pady=8)  # Display the tagline.
        tk.Label(self.root, text="A simple educational banking simulator", font=("Arial", 10), bg=BG, fg="#718096").pack(pady=5)  # Explain that this is a demo.
        self.make_button(self.root, "SIGN IN", self.show_login).pack(pady=(55, 12))  # Add the sign-in button.
        self.make_button(self.root, "CREATE NEW ACCOUNT", self.show_register, GREEN).pack(pady=10)  # Add the registration button.
        tk.Label(self.root, text="Demo only — no real bank or SMS connection", font=("Arial", 9), bg=BG, fg="#718096").pack(side="bottom", pady=20)  # Show the simulator warning.

    def show_register(self):  # Display the new customer registration form.
        self.clear_screen()  # Clear the previous screen.
        self.make_title("CREATE YOUR ACCOUNT")  # Display the screen heading.
        form = tk.Frame(self.root, bg=BG)  # Create a frame to hold the form.
        form.pack()  # Display the form frame.
        name = self.make_entry(form, "Full name")  # Add the customer's name input.
        phone = self.make_entry(form, "10-digit mobile number")  # Add the phone number input.
        email = self.make_entry(form, "Email address")  # Add the email input.
        pin = self.make_entry(form, "Create a 4-digit PIN", "*")  # Add the secret PIN input.
        amount = self.make_entry(form, "Opening deposit (minimum ₹3,000)")  # Add the opening deposit input.
        def submit():  # Define what happens when the customer submits the form.
            try:  # Start a safe error-handling section.
                account = self.bank.create_account(name.get(), phone.get(), email.get(), pin.get(), amount.get())  # Ask the banking manager to create the account.
                messagebox.showinfo("Account created", f"Welcome, {account['name']}!\nYour account number is {account['account_number']}")  # Show the new account number.
                self.current_phone = phone.get().strip()  # Remember the new customer's phone number.
                self.show_dashboard()  # Open the customer's dashboard.
            except BankingError as error:  # Catch expected validation or banking errors.
                messagebox.showerror("Unable to create account", str(error))  # Explain the problem to the customer.
        self.make_button(self.root, "CREATE ACCOUNT", submit, GREEN).pack(pady=20)  # Add the registration submit button.
        self.make_button(self.root, "BACK", self.show_welcome).pack()  # Add a button to return to the welcome screen.

    def show_login(self):  # Display the existing customer login form.
        self.clear_screen()  # Clear the previous screen.
        self.make_title("SIGN IN TO YOUR ACCOUNT")  # Display the screen heading.
        form = tk.Frame(self.root, bg=BG)  # Create a frame for login inputs.
        form.pack(pady=10)  # Display the login frame.
        phone = self.make_entry(form, "Registered mobile number")  # Add the phone number input.
        pin = self.make_entry(form, "4-digit PIN", "*")  # Add the PIN input.
        def submit():  # Define the login button action.
            try:  # Start safe error handling.
                self.bank.authenticate(phone.get(), pin.get())  # Check the phone number and PIN.
                otp = self.bank.create_demo_otp()  # Generate a temporary demonstration OTP.
                messagebox.showinfo("Demo OTP", f"Your simulated OTP is: {otp}\n\nReal SMS delivery is not connected.")  # Display the demo OTP inside the app.
                entered = simpledialog.askstring("OTP verification", "Enter the 6-digit demo OTP:", parent=self.root)  # Ask the customer to enter the OTP.
                if entered is None or entered.strip() != otp:  # Check whether the OTP is missing or incorrect.
                    messagebox.showerror("Verification failed", "The OTP was incorrect or cancelled.")  # Display the verification error.
                    return  # Stop the login process.
                self.current_phone = phone.get().strip()  # Remember the signed-in customer's phone number.
                messagebox.showinfo("Welcome", "Login successful.")  # Confirm successful login.
                self.show_dashboard()  # Open the customer's dashboard.
            except BankingError as error:  # Catch an incorrect phone number or PIN.
                messagebox.showerror("Sign in failed", str(error))  # Display the login error.
        self.make_button(self.root, "VERIFY AND SIGN IN", submit, GREEN).pack(pady=20)  # Add the login button.
        self.make_button(self.root, "BACK", self.show_welcome).pack()  # Add a button to return to the welcome screen.

    def show_dashboard(self):  # Display the main banking dashboard.
        self.clear_screen()  # Clear the previous screen.
        account = self.bank.get_account(self.current_phone)  # Load the signed-in customer's account.
        header = tk.Frame(self.root, bg=NAVY)  # Create a coloured dashboard header.
        header.pack(fill="x")  # Stretch the header across the window.
        tk.Label(header, text=f" DIGITAL BANK     Welcome, {account['name']}", font=("Arial", 17, "bold"), bg=NAVY, fg=WHITE).pack(side="left", padx=18, pady=18)  # Display the welcome message.
        self.make_button(header, "LOG OUT", self.logout, GREEN).pack(side="right", padx=18, pady=10)  # Add the logout button.
        tk.Label(self.root, text="ACCOUNT OVERVIEW", font=("Arial", 22, "bold"), bg=BG, fg=NAVY).pack(pady=(35, 10))  # Display the dashboard heading.
        card = tk.Frame(self.root, bg=WHITE, padx=35, pady=22, relief="groove", bd=1)  # Create a card for balance information.
        card.pack(pady=10)  # Display the balance card.
        tk.Label(card, text="AVAILABLE BALANCE", font=("Arial", 11, "bold"), bg=WHITE, fg="#526579").pack()  # Display the balance label.
        tk.Label(card, text=f"₹{account['balance']:,.2f}", font=("Arial", 30, "bold"), bg=WHITE, fg=GREEN).pack(pady=8)  # Display the customer's balance.
        tk.Label(self.root, text=f"Account Number: {account['account_number']}     |     Mobile: {account['phone']}", font=("Arial", 11), bg=BG, fg="#526579").pack(pady=8)  # Display account identifiers.
        grid = tk.Frame(self.root, bg=BG)  # Create a frame for banking action buttons.
        grid.pack(pady=28)  # Display the action button frame.
        actions = [("DEPOSIT", self.deposit, GREEN), ("WITHDRAW", self.withdraw, NAVY), ("TRANSFER", self.transfer, NAVY), ("TRANSACTIONS", self.show_transactions, NAVY), ("MY PROFILE", self.show_profile, NAVY)]  # Store each action's label and function.
        for index, (label, action, colour) in enumerate(actions):  # Go through each dashboard action.
            button = self.make_button(grid, label, action, colour)  # Create the action button.
            button.grid(row=index // 2, column=index % 2, padx=12, pady=10)  # Place the button in a two-column layout.
        tk.Label(self.root, text="Educational demo only. Do not use real banking credentials or money.", font=("Arial", 9), bg=BG, fg="#718096").pack(side="bottom", pady=15)  # Repeat the educational-use warning.

    def ask_amount(self, title):  # Ask the customer for a money amount.
        value = simpledialog.askstring(title, "Enter amount in ₹:", parent=self.root)  # Display an amount input popup.
        return value  # Return the entered amount.

    def deposit(self):  # Handle a deposit transaction.
        value = self.ask_amount("Deposit money")  # Ask for the deposit amount.
        if value is None:  # Check whether the customer cancelled.
            return  # Stop the operation.
        try:  # Start safe error handling.
            balance = self.bank.deposit(self.current_phone, value)  # Add the amount to the account.
            messagebox.showinfo("Deposit successful", f"New balance: ₹{balance:,.2f}")  # Show the updated balance.
            self.show_dashboard()  # Refresh the dashboard.
        except BankingError as error:  # Catch invalid amounts.
            messagebox.showerror("Deposit failed", str(error))  # Display the reason.

    def withdraw(self):  # Handle a withdrawal transaction.
        value = self.ask_amount("Withdraw money")  # Ask for the withdrawal amount.
        if value is None:  # Check whether the customer cancelled.
            return  # Stop the operation.
        try:  # Start safe error handling.
            balance = self.bank.withdraw(self.current_phone, value)  # Subtract the amount from the account.
            messagebox.showinfo("Withdrawal successful", f"New balance: ₹{balance:,.2f}")  # Show the updated balance.
            self.show_dashboard()  # Refresh the dashboard.
        except BankingError as error:  # Catch insufficient balance or invalid amounts.
            messagebox.showerror("Withdrawal failed", str(error))  # Display the reason.

    def transfer(self):  # Handle a transfer to another registered account.
        receiver = simpledialog.askstring("Transfer money", "Enter receiver's account number:", parent=self.root)  # Ask for the receiver account number.
        if receiver is None:  # Check whether the customer cancelled.
            return  # Stop the operation.
        amount = self.ask_amount("Transfer money")  # Ask for the transfer amount.
        if amount is None:  # Check whether the customer cancelled.
            return  # Stop the operation.
        try:  # Start safe error handling.
            balance = self.bank.transfer(self.current_phone, receiver.strip(), amount)  # Transfer money between the two accounts.
            messagebox.showinfo("Transfer successful", f"Transfer completed.\nYour new balance: ₹{balance:,.2f}")  # Confirm the transfer.
            self.show_dashboard()  # Refresh the dashboard.
        except BankingError as error:  # Catch invalid receiver or balance errors.
            messagebox.showerror("Transfer failed", str(error))  # Display the reason.

    def show_transactions(self):  # Display the customer's transaction history.
        account = self.bank.get_account(self.current_phone)  # Load the current account.
        self.clear_screen()  # Clear the dashboard.
        self.make_title("TRANSACTION HISTORY")  # Display the history heading.
        box = tk.Text(self.root, width=95, height=22, font=("Consolas", 10), wrap="word")  # Create a text area for transaction details.
        box.pack(padx=20, pady=10)  # Display the transaction text area.
        if not account["transactions"]:  # Check whether there are any transactions.
            box.insert("end", "No transactions yet.")  # Display an empty-history message.
        for item in reversed(account["transactions"]):  # Display newest transactions first.
            box.insert("end", f"{item['date']} | {item['type']} | ₹{item['amount']:,.2f} | {item['details']}\\n")  # Add one transaction line.
        box.configure(state="disabled")  # Prevent editing of transaction history.
        self.make_button(self.root, "BACK TO DASHBOARD", self.show_dashboard).pack(pady=10)  # Add a dashboard return button.

    def show_profile(self):  # Display basic customer profile information.
        account = self.bank.get_account(self.current_phone)  # Load the current account.
        self.clear_screen()  # Clear the dashboard.
        self.make_title("MY PROFILE")  # Display the profile heading.
        details = f"Name: {account['name']}\\n\\nMobile: {account['phone']}\\n\\nEmail: {account['email']}\\n\\nAccount Number: {account['account_number']}\\n\\nAccount Balance: ₹{account['balance']:,.2f}"  # Prepare the profile details.
        tk.Label(self.root, text=details, font=("Arial", 13), bg=WHITE, fg=NAVY, justify="left", padx=35, pady=25).pack(pady=25)  # Display the profile details.
        self.make_button(self.root, "BACK TO DASHBOARD", self.show_dashboard).pack()  # Add a dashboard return button.

    def logout(self):  # Sign the customer out of the application.
        self.current_phone = None  # Clear the signed-in customer's phone number.
        self.show_welcome()  # Return to the welcome screen.


if __name__ == "__main__":  # Check whether this file is being run directly.
    window = tk.Tk()  # Create the main application window.
    app = BankingApp(window)  # Start the banking application.
    window.mainloop()  # Keep the GUI running until the user closes it.

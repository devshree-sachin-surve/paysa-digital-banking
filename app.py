"""Paysa Digital Banking & Wallet Simulator (CustomTkinter UI)."""

from tkinter import messagebox, simpledialog
import customtkinter as ctk

from banking_core import Bank, BankingError

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

BRAND_NAVY = "#0B2545"
BRAND_BLUE = "#1D4ED8"
BRAND_RED = "#DC2626"
EMERALD = "#059669"

DISPLAY_FONT = "Bahnschrift"
BODY_FONT = "Segoe UI"
MONO_FONT = "Consolas"


class PaysaBankingApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.bank = Bank(seed_demo=True)
        self.current_phone = None
        self.show_card_number = False

        self.title("Paysa Digital Banking — Educational Simulator")
        self.geometry("1180x780")
        self.minsize(980, 660)
        self.show_welcome()

    def clear_screen(self):
        for w in self.winfo_children():
            w.destroy()

    # =========================================================================
    # 1. WELCOME, QUICK DEMO LOGIN & REGISTRATION
    # =========================================================================
    def show_welcome(self):
        self.clear_screen()
        bg = ctk.CTkFrame(self, fg_color=("#EEF2FF", "#0F172A"), corner_radius=0)
        bg.pack(fill="both", expand=True)

        card = ctk.CTkFrame(bg, width=500, corner_radius=20, fg_color=("white", "#1E293B"))
        card.place(relx=0.5, rely=0.5, anchor="center")

        banner = ctk.CTkFrame(card, fg_color=BRAND_NAVY, corner_radius=16, height=90)
        banner.pack(fill="x", padx=16, pady=(16, 12))
        banner.pack_propagate(False)
        ctk.CTkLabel(
            banner, text="PAYSA DIGITAL BANK", font=ctk.CTkFont(family=DISPLAY_FONT, size=24, weight="bold"), text_color="white"
        ).pack(pady=(18, 2))
        ctk.CTkLabel(
            banner, text="UPI • Bills & Recharges • Cards • Transfers", font=ctk.CTkFont(family=BODY_FONT, size=12), text_color="#93C5FD"
        ).pack()

        ctk.CTkLabel(
            card,
            text="Ready-to-Test Dummy Accounts Included:\nPrimary: 9876543210 (PIN: 1234)  |  Receiver: 9876543211 (PIN: 4321)",
            font=ctk.CTkFont(family=BODY_FONT, size=12),
            text_color="#64748B",
            justify="center",
        ).pack(pady=(4, 14), padx=20)

        ctk.CTkButton(
            card,
            text="One-Click Demo Login (Aarav Mehta)",
            height=44,
            corner_radius=12,
            fg_color=EMERALD,
            hover_color="#047857",
            font=ctk.CTkFont(family=BODY_FONT, size=14, weight="bold"),
            command=self._quick_demo_login,
        ).pack(fill="x", padx=36, pady=6)

        ctk.CTkButton(
            card,
            text="Sign In with Mobile & PIN",
            height=42,
            corner_radius=12,
            fg_color=BRAND_BLUE,
            hover_color="#1E40AF",
            font=ctk.CTkFont(family=BODY_FONT, size=14, weight="bold"),
            command=self.show_login,
        ).pack(fill="x", padx=36, pady=6)

        ctk.CTkButton(
            card,
            text="Create New Account",
            height=42,
            corner_radius=12,
            fg_color="transparent",
            border_width=2,
            border_color=BRAND_BLUE,
            text_color=(BRAND_BLUE, "#93C5FD"),
            hover_color=("#DBEAFE", "#334155"),
            font=ctk.CTkFont(family=BODY_FONT, size=14, weight="bold"),
            command=self.show_register,
        ).pack(fill="x", padx=36, pady=(6, 16))

        ctk.CTkLabel(
            card,
            text="Educational simulator only — no real bank or SMS connection.",
            font=ctk.CTkFont(family=BODY_FONT, size=10),
            text_color="#94A3B8",
        ).pack(pady=(0, 14))

    def _quick_demo_login(self):
        self.bank.seed_demo_accounts()
        self.current_phone = "9876543210"
        self.show_dashboard()

    def show_register(self):
        self.clear_screen()
        bg = ctk.CTkFrame(self, fg_color=("#EEF2FF", "#0F172A"), corner_radius=0)
        bg.pack(fill="both", expand=True)

        card = ctk.CTkFrame(bg, width=460, corner_radius=20, fg_color=("white", "#1E293B"))
        card.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(card, text="Create Digital Account", font=ctk.CTkFont(family=DISPLAY_FONT, size=22, weight="bold")).pack(pady=(20, 10))
        entries = {}
        for key, placeholder, mask in [
            ("name", "Full Name", None),
            ("phone", "10-digit Mobile Number", None),
            ("email", "Email Address", None),
            ("pin", "4-digit Secret PIN", "*"),
            ("amount", "Opening Deposit (min ₹3,000)", None),
        ]:
            e = ctk.CTkEntry(card, width=340, height=38, font=ctk.CTkFont(family=BODY_FONT, size=13), placeholder_text=placeholder, show=mask or "")
            e.pack(pady=6, padx=30)
            entries[key] = e

        def submit():
            try:
                acc = self.bank.create_account(
                    entries["name"].get(),
                    entries["phone"].get(),
                    entries["email"].get(),
                    entries["pin"].get(),
                    entries["amount"].get(),
                )
                messagebox.showinfo("Account Created", f"Welcome {acc['name']}!\nAccount No: {acc['account_number']}")
                self.current_phone = acc["phone"]
                self.show_dashboard()
            except BankingError as err:
                messagebox.showerror("Registration Failed", str(err))

        ctk.CTkButton(card, text="Create Account", width=340, height=40, fg_color=EMERALD, command=submit).pack(pady=(14, 6))
        ctk.CTkButton(card, text="Back", width=340, height=36, fg_color="#64748B", command=self.show_welcome).pack(pady=(0, 18))

    def show_login(self):
        self.clear_screen()
        bg = ctk.CTkFrame(self, fg_color=("#EEF2FF", "#0F172A"), corner_radius=0)
        bg.pack(fill="both", expand=True)

        card = ctk.CTkFrame(bg, width=420, corner_radius=20, fg_color=("white", "#1E293B"))
        card.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(card, text="Sign In to Paysa", font=ctk.CTkFont(family=DISPLAY_FONT, size=22, weight="bold")).pack(pady=(24, 12))
        phone_e = ctk.CTkEntry(card, width=320, height=40, placeholder_text="10-digit Mobile (e.g. 9876543210)")
        pin_e = ctk.CTkEntry(card, width=320, height=40, placeholder_text="4-digit PIN (e.g. 1234)", show="*")
        phone_e.pack(pady=8, padx=30)
        pin_e.pack(pady=8, padx=30)

        def submit():
            try:
                self.bank.authenticate(phone_e.get(), pin_e.get())
                otp = self.bank.create_demo_otp()
                messagebox.showinfo("Demo OTP", f"Simulated OTP: {otp}\n(No real SMS is sent)")
                entered = simpledialog.askstring("OTP Verification", "Enter the 6-digit demo OTP:", parent=self)
                if entered is None or entered.strip() != otp:
                    messagebox.showerror("Verification Failed", "Incorrect or cancelled OTP.")
                    return
                self.current_phone = phone_e.get().strip()
                self.show_dashboard()
            except BankingError as err:
                messagebox.showerror("Sign In Failed", str(err))

        ctk.CTkButton(card, text="Verify & Sign In", width=320, height=42, fg_color=BRAND_BLUE, command=submit).pack(pady=(16, 6))
        ctk.CTkButton(card, text="Back", width=320, height=36, fg_color="#64748B", command=self.show_welcome).pack(pady=(0, 20))

    # =========================================================================
    # 2. PAYSA DASHBOARD SHELL
    # =========================================================================
    def show_dashboard(self, active_tab="home"):
        self.clear_screen()
        account = self.bank.get_account(self.current_phone)

        # Top Bar
        topbar = ctk.CTkFrame(self, height=60, corner_radius=0, fg_color=BRAND_NAVY)
        topbar.pack(side="top", fill="x")
        topbar.pack_propagate(False)

        ctk.CTkLabel(
            topbar, text="PAYSA DIGITAL BANK", font=ctk.CTkFont(family=DISPLAY_FONT, size=18, weight="bold"), text_color="white"
        ).pack(side="left", padx=20)

        ctk.CTkButton(
            topbar, text="Logout", width=85, height=32, fg_color=BRAND_RED, hover_color="#B91C1C", command=self.logout
        ).pack(side="right", padx=16)

        ctk.CTkLabel(
            topbar,
            text=f"Hi, {account['name']}  •  UPI: {account['upi_id']}",
            font=ctk.CTkFont(family=BODY_FONT, size=12, weight="bold"),
            text_color="#BFDBFE",
        ).pack(side="right", padx=10)

        body = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        body.pack(fill="both", expand=True)

        # Left Navigation Sidebar
        sidebar = ctk.CTkFrame(body, width=220, corner_radius=0, fg_color=("#1E293B", "#0F172A"))
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(sidebar, text="PAYSA MENU", font=ctk.CTkFont(family=BODY_FONT, size=11, weight="bold"), text_color="#94A3B8").pack(
            anchor="w", padx=18, pady=(20, 8)
        )

        navs = [
            ("home", "Paysa Home", lambda: self.show_dashboard("home")),
            ("bills", "Bills & Recharges", lambda: self.show_dashboard("bills")),
            ("cards", "Cards & Limits", lambda: self.show_dashboard("cards")),
            ("passbook", "Passbook History", lambda: self.show_dashboard("passbook")),
            ("profile", "My Profile", lambda: self.show_dashboard("profile")),
        ]
        for key, label, cmd in navs:
            ctk.CTkButton(
                sidebar,
                text=label,
                command=cmd,
                height=40,
                corner_radius=10,
                anchor="w",
                font=ctk.CTkFont(family=BODY_FONT, size=13, weight="bold"),
                fg_color=BRAND_BLUE if key == active_tab else "transparent",
                hover_color="#334155",
                text_color="white" if key == active_tab else "#CBD5E1",
            ).pack(fill="x", padx=12, pady=4)

        spacer = ctk.CTkFrame(sidebar, fg_color="transparent")
        spacer.pack(fill="both", expand=True)

        theme_sw = ctk.CTkSwitch(
            sidebar,
            text="Dark Mode",
            command=lambda: ctk.set_appearance_mode("Dark" if ctk.get_appearance_mode() == "Light" else "Light"),
            text_color="#CBD5E1",
        )
        theme_sw.pack(anchor="w", padx=18, pady=18)

        self.content = ctk.CTkScrollableFrame(body, fg_color=("#F1F5F9", "#111827"), corner_radius=0)
        self.content.pack(side="right", fill="both", expand=True)

        if active_tab == "home":
            self._render_home(account)
        elif active_tab == "bills":
            self._render_bills(account)
        elif active_tab == "cards":
            self._render_cards(account)
        elif active_tab == "passbook":
            self._render_passbook(account)
        elif active_tab == "profile":
            self._render_profile(account)

    def _render_home(self, account):
        # Balance & Rewards Hero Row
        hero = ctk.CTkFrame(self.content, fg_color="transparent")
        hero.pack(fill="x", padx=22, pady=(18, 10))

        bal_card = ctk.CTkFrame(hero, corner_radius=16, fg_color=BRAND_NAVY)
        bal_card.pack(side="left", fill="both", expand=True, padx=(0, 8))
        ctk.CTkLabel(bal_card, text="PAYSA WALLET & BANK BALANCE", font=ctk.CTkFont(family=BODY_FONT, size=11, weight="bold"), text_color="#93C5FD").pack(
            anchor="w", padx=20, pady=(16, 2)
        )
        ctk.CTkLabel(bal_card, text=f"₹{account['balance']:,.2f}", font=ctk.CTkFont(family=DISPLAY_FONT, size=32, weight="bold"), text_color="white").pack(
            anchor="w", padx=20
        )
        ctk.CTkLabel(
            bal_card,
            text=f"A/C: {account['account_number']}   •   UPI: {account['upi_id']}",
            font=ctk.CTkFont(family=BODY_FONT, size=12),
            text_color="#CBD5E1",
        ).pack(anchor="w", padx=20, pady=(4, 16))

        pts_card = ctk.CTkFrame(hero, width=260, corner_radius=16, fg_color=("white", "#1F2937"))
        pts_card.pack(side="right", fill="y", padx=(8, 0))
        pts_card.pack_propagate(False)
        ctk.CTkLabel(pts_card, text="CASHPOINTS REWARDS", font=ctk.CTkFont(family=BODY_FONT, size=11, weight="bold"), text_color="#64748B").pack(
            anchor="w", padx=18, pady=(16, 2)
        )
        ctk.CTkLabel(
            pts_card, text=f"{account.get('cashpoints', 0)} Pts", font=ctk.CTkFont(family=DISPLAY_FONT, size=26, weight="bold"), text_color=EMERALD
        ).pack(anchor="w", padx=18)
        ctk.CTkButton(
            pts_card, text="Redeem to Wallet", height=32, fg_color=EMERALD, command=self._redeem_points_action
        ).pack(fill="x", padx=18, pady=(12, 14))

        # Quick Paysa Actions Grid
        ctk.CTkLabel(self.content, text="Quick Pay & Transfers", font=ctk.CTkFont(family=BODY_FONT, size=16, weight="bold")).pack(
            anchor="w", padx=22, pady=(10, 6)
        )
        actions_frame = ctk.CTkFrame(self.content, fg_color=("white", "#1F2937"), corner_radius=16)
        actions_frame.pack(fill="x", padx=22, pady=4)

        quick_actions = [
            ("Scan & Pay / UPI", BRAND_BLUE, self._upi_pay_action),
            ("Add Money", EMERALD, self._deposit_action),
            ("Bank Transfer", "#0284C7", self._transfer_action),
            ("Withdraw", "#D97706", self._withdraw_action),
            ("Pay Bills & Recharge", "#7C3AED", lambda: self.show_dashboard("bills")),
            ("Passbook", "#334155", lambda: self.show_dashboard("passbook")),
        ]
        for idx, (label, color, cmd) in enumerate(quick_actions):
            r, c = divmod(idx, 3)
            actions_frame.grid_columnconfigure(c, weight=1)
            ctk.CTkButton(
                actions_frame,
                text=label,
                height=52,
                corner_radius=12,
                fg_color=color,
                font=ctk.CTkFont(family=BODY_FONT, size=14, weight="bold"),
                command=cmd,
            ).grid(row=r, column=c, padx=10, pady=10, sticky="ew")

        # Recent Activity Preview
        ctk.CTkLabel(self.content, text="Recent Transactions", font=ctk.CTkFont(family=BODY_FONT, size=16, weight="bold")).pack(
            anchor="w", padx=22, pady=(14, 6)
        )
        recent_box = ctk.CTkFrame(self.content, fg_color=("white", "#1F2937"), corner_radius=14)
        recent_box.pack(fill="x", padx=22, pady=(0, 20))
        txns = list(reversed(account["transactions"]))[:5]
        if not txns:
            ctk.CTkLabel(recent_box, text="No transactions yet.", text_color="#64748B").pack(pady=16)
        for t in txns:
            row = ctk.CTkFrame(recent_box, fg_color=("#F8FAFC", "#374151"), corner_radius=8)
            row.pack(fill="x", padx=12, pady=4)
            ctk.CTkLabel(row, text=f"{t['type']}  •  {t['details']}", font=ctk.CTkFont(family=BODY_FONT, size=12, weight="bold")).pack(
                side="left", padx=12, pady=8
            )
            ctk.CTkLabel(row, text=f"₹{t['amount']:,.2f}", font=ctk.CTkFont(family=MONO_FONT, size=12, weight="bold")).pack(
                side="right", padx=12
            )

    def _render_bills(self, account):
        ctk.CTkLabel(self.content, text="Bills & Recharges (Paysa)", font=ctk.CTkFont(family=DISPLAY_FONT, size=20, weight="bold")).pack(
            anchor="w", padx=22, pady=(18, 8)
        )
        card = ctk.CTkFrame(self.content, fg_color=("white", "#1F2937"), corner_radius=16)
        card.pack(fill="x", padx=22, pady=8)

        cat_menu = ctk.CTkOptionMenu(
            card, values=["Mobile Recharge", "Electricity Bill", "DTH Recharge", "Broadband", "FASTag"], width=260
        )
        ref_e = ctk.CTkEntry(card, width=320, placeholder_text="Mobile / Consumer / Vehicle Number")
        amt_e = ctk.CTkEntry(card, width=320, placeholder_text="Amount (₹)")

        ctk.CTkLabel(card, text="Biller Category", font=ctk.CTkFont(family=BODY_FONT, size=12, weight="bold")).pack(anchor="w", padx=20, pady=(16, 4))
        cat_menu.pack(anchor="w", padx=20)
        ctk.CTkLabel(card, text="Consumer / Mobile Number", font=ctk.CTkFont(family=BODY_FONT, size=12, weight="bold")).pack(anchor="w", padx=20, pady=(12, 4))
        ref_e.pack(anchor="w", padx=20)
        ctk.CTkLabel(card, text="Bill Amount (₹)", font=ctk.CTkFont(family=BODY_FONT, size=12, weight="bold")).pack(anchor="w", padx=20, pady=(12, 4))
        amt_e.pack(anchor="w", padx=20)

        def pay_now():
            try:
                res = self.bank.pay_bill_or_recharge(self.current_phone, cat_menu.get(), ref_e.get(), amt_e.get())
                messagebox.showinfo(
                    "Payment Successful",
                    f"{cat_menu.get()} paid!\n+{res['cashpoints_earned']} CashPoints earned.\nBalance: ₹{res['balance']:,.2f}",
                )
                self.show_dashboard("bills")
            except BankingError as err:
                messagebox.showerror("Payment Failed", str(err))

        ctk.CTkButton(card, text="Pay Bill Now", height=40, fg_color=BRAND_BLUE, command=pay_now).pack(
            anchor="w", padx=20, pady=18
        )

    def _render_cards(self, account):
        ctk.CTkLabel(self.content, text="Virtual Card & Security Controls", font=ctk.CTkFont(family=DISPLAY_FONT, size=20, weight="bold")).pack(
            anchor="w", padx=22, pady=(18, 8)
        )
        is_frozen = account.get("card_frozen", False)
        vcard = ctk.CTkFrame(self.content, width=440, height=220, corner_radius=18, fg_color="#334155" if is_frozen else BRAND_NAVY)
        vcard.pack(anchor="w", padx=22, pady=10)
        vcard.pack_propagate(False)

        ctk.CTkLabel(vcard, text="PAYSA VIRTUAL DEBIT", font=ctk.CTkFont(family=BODY_FONT, size=12, weight="bold"), text_color="#93C5FD").pack(
            anchor="w", padx=22, pady=(20, 12)
        )
        masked = f"4532  8910  XXXX  {account['card_last4']}"
        full_num = f"4532  8910  7742  {account['card_last4']}"
        ctk.CTkLabel(
            vcard, text=full_num if self.show_card_number else masked, font=ctk.CTkFont(family=MONO_FONT, size=22, weight="bold"), text_color="white"
        ).pack(anchor="w", padx=22, pady=8)
        ctk.CTkLabel(
            vcard,
            text=f"{account['name'].upper()}    |    STATUS: {'FROZEN' if is_frozen else 'ACTIVE'}",
            font=ctk.CTkFont(family=BODY_FONT, size=12, weight="bold"),
            text_color="#FCA5A5" if is_frozen else "#86EFAC",
        ).pack(anchor="w", padx=22, pady=(16, 10))

        ctrl = ctk.CTkFrame(self.content, fg_color="transparent")
        ctrl.pack(anchor="w", padx=22, pady=8)
        ctk.CTkButton(
            ctrl,
            text="Hide Card Number" if self.show_card_number else "Show Card Number",
            fg_color=BRAND_BLUE,
            command=lambda: (setattr(self, "show_card_number", not self.show_card_number), self.show_dashboard("cards")),
        ).pack(side="left", padx=(0, 10))
        ctk.CTkButton(
            ctrl,
            text="Unfreeze Card" if is_frozen else "Freeze Card",
            fg_color=EMERALD if is_frozen else BRAND_RED,
            command=lambda: (self.bank.toggle_card_freeze(self.current_phone), self.show_dashboard("cards")),
        ).pack(side="left")

    def _render_passbook(self, account):
        ctk.CTkLabel(self.content, text="Passbook & Transaction History", font=ctk.CTkFont(family=DISPLAY_FONT, size=20, weight="bold")).pack(
            anchor="w", padx=22, pady=(18, 8)
        )
        box = ctk.CTkFrame(self.content, fg_color=("white", "#1F2937"), corner_radius=14)
        box.pack(fill="both", expand=True, padx=22, pady=(0, 20))
        for t in reversed(account["transactions"]):
            row = ctk.CTkFrame(box, fg_color=("#F8FAFC", "#374151"), corner_radius=8)
            row.pack(fill="x", padx=12, pady=4)
            ctk.CTkLabel(
                row, text=f"{t['date']}  |  {t['type']}  |  {t['details']}", font=ctk.CTkFont(family=BODY_FONT, size=12, weight="bold")
            ).pack(side="left", padx=12, pady=8)
            ctk.CTkLabel(row, text=f"₹{t['amount']:,.2f}", font=ctk.CTkFont(family=MONO_FONT, size=12, weight="bold")).pack(
                side="right", padx=12
            )

    def _render_profile(self, account):
        ctk.CTkLabel(self.content, text="My Profile", font=ctk.CTkFont(family=DISPLAY_FONT, size=20, weight="bold")).pack(
            anchor="w", padx=22, pady=(18, 8)
        )
        card = ctk.CTkFrame(self.content, fg_color=("white", "#1F2937"), corner_radius=16)
        card.pack(fill="x", padx=22, pady=8)
        details = (
            f"Name: {account['name']}\n"
            f"Mobile: {account['phone']}\n"
            f"Email: {account['email']}\n"
            f"Account Number: {account['account_number']}\n"
            f"UPI ID: {account['upi_id']}\n"
            f"Available Balance: ₹{account['balance']:,.2f}\n"
            f"CashPoints: {account.get('cashpoints', 0)}"
        )
        ctk.CTkLabel(card, text=details, font=ctk.CTkFont(family=BODY_FONT, size=14), justify="left").pack(anchor="w", padx=24, pady=24)

    # =========================================================================
    # 3. ACTION HANDLERS
    # =========================================================================
    def _upi_pay_action(self):
        recipient = simpledialog.askstring("Scan & Pay / UPI", "Enter UPI ID (e.g. 9876543211@paysa or shop@upi):", parent=self)
        if not recipient:
            return
        amount = simpledialog.askstring("Scan & Pay / UPI", "Enter amount in ₹:", parent=self)
        if not amount:
            return
        try:
            res = self.bank.pay_by_upi(self.current_phone, recipient, amount)
            messagebox.showinfo("UPI Sent", f"Paid ₹{amount} to {recipient}\n+{res['cashpoints_earned']} CashPoints!\nBalance: ₹{res['balance']:,.2f}")
            self.show_dashboard("home")
        except BankingError as err:
            messagebox.showerror("UPI Failed", str(err))

    def _deposit_action(self):
        val = simpledialog.askstring("Add Money", "Enter amount in ₹:", parent=self)
        if val is None:
            return
        try:
            bal = self.bank.deposit(self.current_phone, val)
            messagebox.showinfo("Money Added", f"New balance: ₹{bal:,.2f}")
            self.show_dashboard("home")
        except BankingError as err:
            messagebox.showerror("Deposit Failed", str(err))

    def _withdraw_action(self):
        val = simpledialog.askstring("Withdraw", "Enter amount in ₹:", parent=self)
        if val is None:
            return
        try:
            bal = self.bank.withdraw(self.current_phone, val)
            messagebox.showinfo("Withdrawal Successful", f"New balance: ₹{bal:,.2f}")
            self.show_dashboard("home")
        except BankingError as err:
            messagebox.showerror("Withdrawal Failed", str(err))

    def _transfer_action(self):
        rec = simpledialog.askstring("Bank Transfer", "Enter receiver account number:", parent=self)
        if rec is None:
            return
        amt = simpledialog.askstring("Bank Transfer", "Enter amount in ₹:", parent=self)
        if amt is None:
            return
        try:
            bal = self.bank.transfer(self.current_phone, rec.strip(), amt)
            messagebox.showinfo("Transfer Successful", f"New balance: ₹{bal:,.2f}")
            self.show_dashboard("home")
        except BankingError as err:
            messagebox.showerror("Transfer Failed", str(err))

    def _redeem_points_action(self):
        try:
            bal = self.bank.redeem_cashpoints(self.current_phone)
            messagebox.showinfo("CashPoints Redeemed", f"Rewards credited to your wallet!\nNew balance: ₹{bal:,.2f}")
            self.show_dashboard("home")
        except BankingError as err:
            messagebox.showerror("Redeem Info", str(err))

    def logout(self):
        self.current_phone = None
        self.show_welcome()


if __name__ == "__main__":
    app = PaysaBankingApp()
    app.mainloop()

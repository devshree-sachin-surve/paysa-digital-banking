# Digital Banking & Paysa-Style Wallet Simulator

<p align="left">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/GUI-CustomTkinter-0B2545?style=for-the-badge" alt="CustomTkinter">
  <img src="https://img.shields.io/badge/Tests-unittest%20%2F%20pytest-059669?style=for-the-badge" alt="Tests">
</p>

An educational Python desktop banking and digital wallet simulator inspired by **Paysa**, featuring a modern **CustomTkinter** UI, pre-seeded dummy accounts for instant testing, UPI transfers, bill payments & recharges, virtual card freeze/unfreeze controls, CashPoints rewards, and passbook history.

## Ready-to-Use Dummy Accounts

- **Primary Account:** Mobile `9876543210` | PIN `1234` | Balance `₹25,000.00`
- **Receiver Account:** Mobile `9876543211` | PIN `4321` | Balance `₹15,000.00`

*(Click **One-Click Demo Login** on the welcome screen to test every operation immediately.)*

## Paysa-Style Operations

- **Scan & Pay / UPI:** Instant transfers to UPI IDs (`9876543211@paysa`) or mobile numbers.
- **Bills & Recharges:** Mobile Recharge, Electricity, DTH, Broadband, and FASTag bill payments.
- **Add Money & Withdraw:** Simulated wallet top-ups and withdrawals with ₹3,000 minimum balance protection.
- **Virtual Card & Security:** Show/hide card number and freeze/unfreeze card protection.
- **CashPoints Rewards:** Earn CashPoints on UPI & bill payments and redeem them directly to wallet balance.
- **Passbook History:** Chronological transaction log persisted locally in JSON.

## Architecture

```mermaid
flowchart LR
    A["app.py (CustomTkinter Paysa UI)"] --> B["banking_core.py (Bank Engine)"]
    B --> C["UPI, Bills, Transfers, Card Freeze"]
    B --> D[("banking_data.json")]
```

## Important Safety Note

This is an **educational simulator**, not a real banking application. It does not connect to any bank, UPI network, or SMS gateway.

## Run Locally

```bash
git clone [https://github.com/devshree-sachin-surve/paysa-digital-banking.git](https://github.com/devshree-sachin-surve/paysa-digital-banking.git)
cd paysa-digital-banking
pip install -r requirements.txt
python app.py
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

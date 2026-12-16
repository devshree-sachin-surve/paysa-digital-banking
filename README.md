# Paysa — Digital Banking & UPI Wallet Simulator

<p align="left">
  <a href="https://github.com/devshree-sachin-surve/paysa-digital-banking/actions/workflows/ci.yml">
    <img src="https://github.com/devshree-sachin-surve/paysa-digital-banking/actions/workflows/ci.yml/badge.svg" alt="Python CI">
  </a>
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/GUI-CustomTkinter-0B2545?style=for-the-badge" alt="CustomTkinter">
  <img src="https://img.shields.io/badge/Tests-unittest%20%2F%20pytest-059669?style=for-the-badge" alt="Tests">
</p>

**Paysa** is an educational Python desktop banking and digital wallet simulator built with **CustomTkinter** and a decoupled pure-Python core (`banking_core.py`). It includes pre-seeded dummy accounts for one-click testing, simulated UPI transfers, bill payments & recharges, virtual debit card controls, CashPoints rewards, and passbook history.

## Demo Screenshots

<p align="center">
  <img src="docs/paysa_1.png" alt="Paysa Home Dashboard" width="49%">
</p>

<p align="center">
  <img src="docs/paysa_2.png" alt="Paysa Bills and Recharges" width="49%">
</p>

## Key Features

- **One-Click Demo Login & Dummy Accounts:** Pre-seeded accounts (`9876543210` / PIN `1234` and `9876543211` / PIN `4321`) to test transfers, bills, and rewards immediately.
- **Scan & Pay / UPI:** Instant simulated transfers to `@paysa` UPI IDs or registered 10-digit mobile numbers.
- **Bills & Recharges:** Mobile Recharge, Electricity, DTH, Broadband, and FASTag payments with automatic CashPoints rewards.
- **Add Money, Withdraw & Bank Transfer:** Enforces a `₹3,000.00` minimum remaining balance rule with SHA-256 PIN hashing.
- **Virtual Debit Card Controls:** Show/hide full card details and freeze/unfreeze card transactions in real time.
- **CashPoints & Passbook:** Redeem earned CashPoints directly to wallet balance and track chronological history in `banking_data.json`.

## Architecture

```mermaid
flowchart LR
    A["app.py (CustomTkinter Paysa UI)"] --> B["banking_core.py (Bank Engine)"]
    B --> C["UPI, Bills & Recharges"]
    B --> D["Virtual Card Freeze & CashPoints"]
    B --> E[("banking_data.json (Local Storage)")]
```

## Tech Stack

- **Language:** Python 3.11+
- **GUI:** CustomTkinter (Light / Dark mode toggle)
- **Storage & Security:** JSON persistence + `hashlib` SHA-256 PIN hashing + `Decimal` currency math
- **Testing & CI:** `unittest` / `pytest` + GitHub Actions

## Run Locally

```bash
git clone [https://github.com/devshree-sachin-surve/paysa-digital-banking.git](https://github.com/devshree-sachin-surve/paysa-digital-banking.git)
cd paysa-digital-banking
pip install -r requirements.txt
python app.py
```

Run the headless unit test suite:

```bash
python -m unittest discover -s tests -v
```

## Important Safety Note

This is an **educational simulator**, not a real banking application. It does not connect to any bank, UPI network, or SMS gateway, and `banking_data.json` is excluded via `.gitignore`.

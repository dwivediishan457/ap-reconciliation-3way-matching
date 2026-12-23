from pathlib import Path
import pandas as pd


# Project data directory (fixed to point to project root, matching matching_engine.py)
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


# Bank statement transactions
bank_transactions = [
    {
        "transaction_id": "B001",
        "date": "2026-10-01",
        "amount": 50000.00,
        "reference": "INV1001",
        "narration": "ABC CUSTOMER PAYMENT INV1001",
    },
    {
        "transaction_id": "B002",
        "date": "2026-10-02",
        "amount": -12000.00,
        "reference": "PAY2001",
        "narration": "ACME SUPPLIER PAYMENT PAY2001",
    },
    {
        "transaction_id": "B003",
        "date": "2026-10-05",
        "amount": 25000.00,
        "reference": "INV1002",
        "narration": "XYZ LTD CUSTOMER RECEIPT",
    },
    {
        "transaction_id": "B004",
        "date": "2026-10-06",
        "amount": -150.00,
        "reference": "FEE001",
        "narration": "MONTHLY BANK SERVICE CHARGE",
    },
    {
        "transaction_id": "B005",
        "date": "2026-10-08",
        "amount": -8000.00,
        "reference": "PAY2002",
        "narration": "OFFICE RENT PAYMENT",
    },
    {
        "transaction_id": "B006",
        "date": "2026-10-09",
        "amount": 18000.00,
        "reference": "INV1003",
        "narration": "NORTHSTAR CUSTOMER PAYMENT",
    },
    {
        "transaction_id": "B007",
        "date": "2026-10-09",
        "amount": 18000.00,
        "reference": "INV1003",
        "narration": "NORTHSTAR CUSTOMER PAYMENT",
    },
    {
        "transaction_id": "B008",
        "date": "2026-10-10",
        "amount": 7500.00,
        "reference": "INV1004",
        "narration": "DELTA CUSTOMER PAYMENT",
    },
    {
        "transaction_id": "B009",
        "date": "2026-10-10",
        "amount": -3200.00,
        "reference": "MISC2003",
        "narration": "MISC EQ VEND",  # Too short for fuzzy matching, forcing AI evaluation
    },
]


# Internal general ledger transactions
ledger_transactions = [
    {
        "transaction_id": "L001",
        "date": "2026-10-01",
        "amount": 50000.00,
        "reference": "INV1001",
        "narration": "Receipt ABC against invoice 1001",
    },
    {
        "transaction_id": "L002",
        "date": "2026-10-04",
        "amount": -12000.00,
        "reference": "PAY2001",
        "narration": "Payment to ACME supplier",
    },
    {
        "transaction_id": "L003",
        "date": "2026-10-06",
        "amount": 25000.00,
        "reference": "INV1002",
        "narration": "XYZ invoice 1002 receipt",
    },
    {
        "transaction_id": "L004",
        "date": "2026-10-08",
        "amount": -8000.00,
        "reference": "PAY2002",
        "narration": "Office rent for October",
    },
    {
        "transaction_id": "L005",
        "date": "2026-10-09",
        "amount": 18000.00,
        "reference": "INV1003",
        "narration": "Northstar receipt invoice 1003",
    },
    {
        "transaction_id": "L006",
        "date": "2026-10-10",
        "amount": 7500.00,
        "reference": "INV1004",
        "narration": "Delta customer invoice receipt",
    },
    {
        "transaction_id": "L007",
        "date": "2026-10-10",
        "amount": -3200.00,
        "reference": "PAY2003",
        "narration": "Office equipment vendor payment",
    },
]


# Export synthetic records
pd.DataFrame(bank_transactions).to_csv(
    DATA_DIR / "bank_statement.csv",
    index=False,
)

pd.DataFrame(ledger_transactions).to_csv(
    DATA_DIR / "general_ledger.csv",
    index=False,
)

print("Synthetic financial data generated successfully.")
print(f"Bank transactions: {len(bank_transactions)}")
print(f"Ledger transactions: {len(ledger_transactions)}")
print(f"Output directory: {DATA_DIR}")

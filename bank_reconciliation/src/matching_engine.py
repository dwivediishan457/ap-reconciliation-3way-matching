

from pathlib import Path
from difflib import SequenceMatcher

import pandas as pd


# Resolve all paths from this script, never from the terminal location.
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"

BANK_FILE = DATA_DIR / "bank_statement.csv"
LEDGER_FILE = DATA_DIR / "general_ledger.csv"
REPORT_FILE = DATA_DIR / "reconciliation_report.csv"

DATE_WINDOW_DAYS = 3
NARRATION_THRESHOLD = 0.65

REQUIRED_COLUMNS = {
    "transaction_id",
    "date",
    "amount",
    "reference",
    "narration",
}


def load_csv(path):
    if not path.is_file():
        raise FileNotFoundError(
            f"Input file not found: {path}\n"
            f"Expected project data directory: {DATA_DIR}"
        )

    df = pd.read_csv(path)
    df.columns = df.columns.str.strip().str.lower()

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(
            f"{path.name} is missing columns: {sorted(missing)}\n"
            f"Found columns: {list(df.columns)}"
        )

    df["transaction_id"] = (
        df["transaction_id"].fillna("").astype(str).str.strip()
    )

    if df["transaction_id"].eq("").any():
        raise ValueError(
            f"{path.name} contains an empty transaction_id."
        )

    if df["transaction_id"].duplicated().any():
        duplicates = df.loc[
            df["transaction_id"].duplicated(keep=False),
            "transaction_id",
        ].tolist()
        raise ValueError(
            f"Duplicate transaction IDs in {path.name}: {duplicates}"
        )

    df["date"] = pd.to_datetime(df["date"], errors="raise")

    # Normalize to integer paise/cents for reliable comparisons.
    numeric_amounts = pd.to_numeric(df["amount"], errors="raise")
    df["_amount_minor"] = (
        numeric_amounts.mul(100).round().astype("int64")
    )

    for column in ("reference", "narration"):
        df[column] = (
            df[column]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.upper()
        )

    return df


def narration_similarity(left, right):
    if not left or not right:
        return 0.0

    return SequenceMatcher(None, left, right).ratio()


def reconcile(bank, ledger):
    results = []
    matched_bank = set()
    matched_ledger = set()

    # Process bank transactions in order, matching each ledger row once.
    for bank_idx, bank_row in bank.iterrows():
        candidates = []

        for ledger_idx, ledger_row in ledger.iterrows():
            if ledger_idx in matched_ledger:
                continue

            # Amount must match exactly to two decimal places.
            if bank_row["_amount_minor"] != ledger_row["_amount_minor"]:
                continue

            date_gap = abs(
                (bank_row["date"] - ledger_row["date"]).days
            )

            if date_gap > DATE_WINDOW_DAYS:
                continue

            bank_ref = bank_row["reference"]
            ledger_ref = ledger_row["reference"]

            same_reference = bool(
                bank_ref
                and ledger_ref
                and bank_ref == ledger_ref
            )

            similarity = narration_similarity(
                bank_row["narration"],
                ledger_row["narration"],
            )

            # Require an exact reference or sufficiently similar narration.
            if not same_reference and similarity < NARRATION_THRESHOLD:
                continue

            # Prefer reference matches, then description similarity,
            # then the smallest date difference.
            candidates.append(
                (
                    (
                        int(same_reference),
                        similarity,
                        -date_gap,
                    ),
                    ledger_idx,
                    ledger_row,
                    same_reference,
                    similarity,
                    date_gap,
                )
            )

        if not candidates:
            results.append({
                "bank_id": bank_row["transaction_id"],
                "ledger_id": None,
                "bank_date": bank_row["date"].date(),
                "ledger_date": None,
                "bank_amount": bank_row["amount"],
                "ledger_amount": None,
                "status": "UNMATCHED_BANK_ITEM",
                "reason": (
                    "No eligible ledger match with the same amount, "
                    "acceptable date, and matching reference or narration"
                ),
                "confidence": None,
            })
            continue

        candidates.sort(key=lambda item: item[0], reverse=True)

        (
            _,
            ledger_idx,
            ledger_row,
            same_reference,
            similarity,
            date_gap,
        ) = candidates[0]

        matched_bank.add(bank_idx)
        matched_ledger.add(ledger_idx)

        if same_reference:
            confidence = 100
            reason = "Exact reference and amount; date within tolerance"
        else:
            confidence = round(similarity * 100)
            reason = (
                "Amount and narration match; date within tolerance"
            )

        results.append({
            "bank_id": bank_row["transaction_id"],
            "ledger_id": ledger_row["transaction_id"],
            "bank_date": bank_row["date"].date(),
            "ledger_date": ledger_row["date"].date(),
            "bank_amount": bank_row["amount"],
            "ledger_amount": ledger_row["amount"],
            "status": "MATCHED",
            "reason": reason,
            "confidence": confidence,
        })

    # Report every ledger transaction that was not matched.
    for ledger_idx, ledger_row in ledger.iterrows():
        if ledger_idx in matched_ledger:
            continue

        results.append({
            "bank_id": None,
            "ledger_id": ledger_row["transaction_id"],
            "bank_date": None,
            "ledger_date": ledger_row["date"].date(),
            "bank_amount": None,
            "ledger_amount": ledger_row["amount"],
            "status": "UNMATCHED_LEDGER_ITEM",
            "reason": "No eligible bank transaction found",
            "confidence": None,
        })

    columns = [
        "bank_id",
        "ledger_id",
        "bank_date",
        "ledger_date",
        "bank_amount",
        "ledger_amount",
        "status",
        "reason",
        "confidence",
    ]

    return pd.DataFrame(results, columns=columns)


def main():
    print(f"Project directory: {BASE_DIR}")
    print(f"Data directory: {DATA_DIR}")

    bank = load_csv(BANK_FILE)
    ledger = load_csv(LEDGER_FILE)

    print(f"Bank transactions: {len(bank)}")
    print(f"Ledger transactions: {len(ledger)}")

    report = reconcile(bank, ledger)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    report.to_csv(REPORT_FILE, index=False)

    print("\nReconciliation summary:")
    print(report["status"].value_counts().to_string())

    print("\nReconciliation report:")
    print(report.to_string(index=False))

    print(f"\nReport saved to: {REPORT_FILE}")


if __name__ == "__main__":
    main()

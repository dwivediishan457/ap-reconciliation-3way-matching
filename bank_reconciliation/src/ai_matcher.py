import json
from pathlib import Path
import ollama
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
REPORT_FILE = DATA_DIR / "reconciliation_report.csv"
BANK_FILE = DATA_DIR / "bank_statement.csv"
LEDGER_FILE = DATA_DIR / "general_ledger.csv"

MODEL_NAME = "llama3.2"


def run_ai_reconciliation():
    if not REPORT_FILE.is_file():
        print("Reconciliation report not found. Run matching_engine.py first.")
        return

    report = pd.read_csv(REPORT_FILE)
    bank_df = pd.read_csv(BANK_FILE)
    ledger_df = pd.read_csv(LEDGER_FILE)

    # Filter out unmatched items
    unmatched_bank = report[report["status"] == "UNMATCHED_BANK_ITEM"]
    unmatched_ledger = report[report["status"] == "UNMATCHED_LEDGER_ITEM"]

    print(f"Found {len(unmatched_bank)} unmatched bank items and {len(unmatched_ledger)} unmatched ledger items.")
    print("Running Ollama AI semantic analysis...")

    ai_matches = []
    matched_bank_ids = set()
    matched_ledger_ids = set()

    for _, bank_row in unmatched_bank.iterrows():
        bank_tx = bank_df[bank_df["transaction_id"].astype(str) == str(bank_row["bank_id"])].to_dict(orient="records")
        if not bank_tx:
            continue
        b_item = bank_tx[0]

        for _, ledger_row in unmatched_ledger.iterrows():
            if ledger_row["ledger_id"] in matched_ledger_ids:
                continue
                
            ledger_tx = ledger_df[ledger_df["transaction_id"].astype(str) == str(ledger_row["ledger_id"])].to_dict(orient="records")
            if not ledger_tx:
                continue
            l_item = ledger_tx[0]

            prompt = f"""
You are an expert AI financial auditor. Compare the following Bank Transaction and Ledger Transaction to see if they refer to the same financial event despite variations in narration or minor date gaps.

Bank Transaction:
- Date: {b_item['date']}
- Amount: {b_item['amount']}
- Reference: {b_item['reference']}
- Narration: {b_item['narration']}

Ledger Transaction:
- Date: {l_item['date']}
- Amount: {l_item['amount']}
- Reference: {l_item['reference']}
- Narration: {l_item['narration']}

Analyze if these match. Output STRICTLY in valid JSON format with keys:
- "is_match": true or false
- "confidence": integer between 0 and 100
- "reason": brief explanation
"""

            try:
                response = ollama.chat(
                    model=MODEL_NAME,
                    messages=[{"role": "user", "content": prompt}],
                    format="json",
                )
                result = json.loads(response["message"]["content"])

                if result.get("is_match") and result.get("confidence", 0) >= 75:
                    ai_matches.append({
                        "bank_id": b_item["transaction_id"],
                        "ledger_id": l_item["transaction_id"],
                        "bank_date": b_item["date"],
                        "ledger_date": l_item["date"],
                        "bank_amount": b_item["amount"],
                        "ledger_amount": l_item["amount"],
                        "status": "AI_MATCHED",
                        "reason": f"AI Insight: {result.get('reason')}",
                        "confidence": result.get("confidence"),
                    })
                    matched_bank_ids.add(b_item["transaction_id"])
                    matched_ledger_ids.add(l_item["transaction_id"])
                    print(f"-> Match found by AI: Bank {b_item['transaction_id']} <-> Ledger {l_item['transaction_id']}")
                    break
            except Exception as e:
                print(f"Error communicating with Ollama: {e}")

    if ai_matches:
        # Remove old unmatched rows that were resolved by AI
        report = report[~report["bank_id"].isin(matched_bank_ids)]
        report = report[~report["ledger_id"].isin(matched_ledger_ids)]
        
        # Append AI matches
        ai_df = pd.DataFrame(ai_matches)
        report = pd.concat([report, ai_df], ignore_index=True)
        
        # Save updated report
        report.to_csv(REPORT_FILE, index=False)
        print(f"\nSuccessfully saved {len(ai_matches)} AI matches to reconciliation report.")
    else:
        print("\nOllama AI found no additional valid ambiguous matches.")


if __name__ == "__main__":
    run_ai_reconciliation()


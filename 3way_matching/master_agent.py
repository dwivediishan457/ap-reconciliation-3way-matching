import pandas as pd
from invoice_agent import InvoiceAgent
from grn_agent import GRNAgent


class MasterAgent:
    def __init__(self, invoice_path: str, grn_path: str):
        self.invoice_agent = InvoiceAgent(invoice_path)
        self.grn_agent = GRNAgent(grn_path)

    def _validate_columns(self, df: pd.DataFrame, required: list[str], source_name: str):
        missing = [col for col in required if col not in df.columns]
        if missing:
            raise ValueError(
                f"{source_name} file is missing required columns: {missing}. "
                f"Found columns: {list(df.columns)}"
            )

    def _normalize_qty(self, df: pd.DataFrame, source_name: str) -> pd.DataFrame:
        self._validate_columns(df, ["quantity"], source_name)
        if "unit" in df.columns:
            df["qty_in_kg"] = df.apply(
                lambda row: (
                    float(row["quantity"]) / 1000.0
                    if str(row["unit"]).strip().lower() in ["gm", "g", "gram", "grams"]
                    else float(row["quantity"])
                ),
                axis=1,
            )
        else:
            df["qty_in_kg"] = df["quantity"].astype(float)
        return df

    def reconcile(self) -> pd.DataFrame:
        """Merges invoice and GRN data to perform reconciliation."""
        df_inv = self._normalize_qty(self.invoice_agent.load_data(), "Invoice")
        df_grn = self._normalize_qty(self.grn_agent.load_data(), "GRN")

        # Determine join keys (use invoice_number if present in both, otherwise po_number)
        join_keys = ["po_number"]
        if "invoice_number" in df_inv.columns and "invoice_number" in df_grn.columns:
            join_keys.append("invoice_number")

        self._validate_columns(df_inv, join_keys, "Invoice")
        self._validate_columns(df_grn, join_keys, "GRN")

        merged = pd.merge(
            df_inv,
            df_grn,
            on=join_keys,
            suffixes=("_inv", "_grn"),
            how="outer",
        )

        def calculate_status(row):
            inv_qty = row.get("qty_in_kg_inv")
            grn_qty = row.get("qty_in_kg_grn")
            if pd.isna(inv_qty) or pd.isna(grn_qty):
                return "MISSING_DOCUMENT"
            elif abs(inv_qty - grn_qty) < 1e-4:
                return "MATCHED - APPROVED FOR PAYMENT"
            else:
                return "QUANTITY_MISMATCH"

        merged["reconciliation_status"] = merged.apply(calculate_status, axis=1)
        return merged

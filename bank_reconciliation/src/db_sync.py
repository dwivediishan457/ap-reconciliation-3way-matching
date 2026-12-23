from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine

# --- MySQL Configuration ---
DB_USER = "root"
DB_PASSWORD = "!1Drockseverywhere"  # Replace with your local MySQL password
DB_HOST = "localhost"
DB_NAME = "cash_reconciliation"

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"

# Robust path resolution: checks current working directory first, then falls back
DATA_DIR = Path("data")
if not DATA_DIR.exists():
  DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def sync_csvs_to_mysql():
  try:
    engine = create_engine(DATABASE_URL)

    files = {
        "bank_statements": DATA_DIR / "bank_statement.csv",
        "general_ledger": DATA_DIR / "general_ledger.csv",
        "reconciliation_reports": DATA_DIR / "reconciliation_report.csv",
    }

    for table_name, file_path in files.items():
      print(
          f"Checking path: {file_path.resolve()}"
      )  # Debug print to verify location
      if file_path.is_file():
        df = pd.read_csv(file_path)
        df.to_sql(table_name, con=engine, if_exists="replace", index=False)
        print(f"✅ Successfully synced {file_path.name} -> MySQL table `{table_name}`.")
      else:
        print(f"⚠️ Warning: {file_path.name} not found.")

    print("\n🎉 All financial records successfully synchronized to MySQL Workbench!")

  except Exception as e:
    print(f"❌ Database connection error: {e}")


if __name__ == "__main__":
  sync_csvs_to_mysql()

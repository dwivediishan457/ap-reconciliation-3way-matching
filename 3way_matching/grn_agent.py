import pandas as pd

class GRNAgent:
    def __init__(self, file_path: str):
        self.file_path = file_path

    def load_data(self) -> pd.DataFrame:
        """Reads the GRN dataset into a pandas DataFrame."""
        df = pd.read_excel(self.file_path)
        return self.clean_and_standardize(df)

    def clean_and_standardize(self, df: pd.DataFrame) -> pd.DataFrame:
        """Standardizes column headers and unit formats for GRN records."""
        df.columns = [col.strip().lower().replace(" ", "_") for col in df.columns]
        
        if 'unit' in df.columns and 'quantity' in df.columns:
            df['qty_in_kg'] = df.apply(
                lambda row: row['quantity'] / 1000 if str(row['unit']).lower() in ['gm', 'g', 'gram'] else row['quantity'],
                axis=1
            )
        return df

if __name__ == "__main__":
    print("GRN Agent initialized successfully.")

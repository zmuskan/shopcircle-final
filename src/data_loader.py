
from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "catalogue.xlsx"


def load_catalogue(path=DATA_PATH):
    """Load the product catalogue from an Excel workbook."""

    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(
            f"Catalogue not found at {path}. "
            "Place catalogue.xlsx inside the data folder."
        )

    try:
        workbook = pd.ExcelFile(path)
        sheets = workbook.sheet_names

        # Select the first sheet containing product records.
        # We inspect headers rather than assuming a sheet position.
        required_columns = {
            "Product ID",
            "Product Name",
            "Brand",
            "Price (INR)",
            "Stock Status",
        }

        selected_sheet = None

        for sheet in sheets:
            preview = pd.read_excel(path, sheet_name=sheet, nrows=0)
            columns = set(preview.columns.astype(str).str.strip())

            if required_columns.issubset(columns):
                selected_sheet = sheet
                break

        if selected_sheet is None:
            raise ValueError(
                "Could not identify the product catalogue sheet. "
                "Check the workbook's column headers."
            )

        df = pd.read_excel(path, sheet_name=selected_sheet)
        df.columns = df.columns.astype(str).str.strip()

        if df.empty:
            raise ValueError("The product catalogue is empty.")

        # Remove completely empty rows.
        df = df.dropna(how="all").reset_index(drop=True)

        # Preserve identifiers as strings.
        df["Product ID"] = df["Product ID"].astype("string").str.strip()

        # Normalise text fields without inventing missing information.
        text_columns = [
            "Product Name",
            "Brand",
            "Stock Status",
            "Processor Tier",
            "Water Resistance",
            "Key Features",
        ]

        for column in text_columns:
            if column in df.columns:
                df[column] = df[column].astype("string").str.strip()
                df[column] = df[column].replace("", pd.NA)

        # Convert numeric fields safely.
        numeric_columns = [
            "Price (INR)",
            "Storage (GB)",
            "RAM (GB)",
            "Battery (mAh)",
            "Main Camera (MP)",
            "Weight (g)",
            "Display Refresh (Hz)",
            "Warranty (months)",
            "Delivery (days)",
        ]

        for column in numeric_columns:
            if column in df.columns:
                df[column] = pd.to_numeric(
                    df[column], errors="coerce"
                )

        # Normalise boolean-like fields.
        boolean_columns = [
            "5G",
            "NFC",
            "Wireless Charging",
            "Dual SIM",
        ]

        for column in boolean_columns:
            if column in df.columns:
                df[column] = (
                    df[column]
                    .astype("string")
                    .str.strip()
                    .str.lower()
                    .map({
                        "yes": True,
                        "true": True,
                        "1": True,
                        "no": False,
                        "false": False,
                        "0": False,
                    })
                    .astype("boolean")
                )

        return df, selected_sheet, sheets

    except Exception as exc:
        raise RuntimeError(
            f"Catalogue loading failed: {exc}"
        ) from exc


def profile_catalogue(df):
    """Return a local data-quality report without printing product records."""

    report = {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "duplicate_product_ids": int(
            df["Product ID"].duplicated().sum()
        ),
        "missing_values": (
            df.isna().sum()
            .loc[lambda x: x > 0]
            .to_dict()
        ),
        "numeric_ranges": {},
    }

    for column in df.select_dtypes(include="number").columns:
        values = df[column].dropna()

        if not values.empty:
            report["numeric_ranges"][column] = {
                "minimum": float(values.min()),
                "maximum": float(values.max()),
            }

    return report

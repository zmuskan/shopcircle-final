
from src.data_loader import load_catalogue, profile_catalogue

df, selected_sheet, sheets = load_catalogue()
report = profile_catalogue(df)

print("\n========== LOCAL DATA VALIDATION ==========")
print("Workbook sheets:", sheets)
print("Selected product sheet:", selected_sheet)
print("Rows:", report["total_rows"])
print("Columns:", report["total_columns"])
print("Duplicate product IDs:", report["duplicate_product_ids"])

print("\nMissing values by column:")
for column, count in report["missing_values"].items():
    print(f"{column}: {count}")

print("\nNumeric field ranges:")
for column, values in report["numeric_ranges"].items():
    print(
        f"{column}: "
        f"{values['minimum']} to {values['maximum']}"
    )

print("\n========== VALIDATION COMPLETE ==========")

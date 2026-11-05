from src.data_loader import load_catalogue
from src.query_parser import parse_query
from src.recommendation_engine import filter_products


df, _, _ = load_catalogue()
queries = [
    "Find me a phone under 20000 with 5G",
    "Find me a phone under 50000 with 5G",
    "I need 256GB storage and 5G",
    "I want a lightweight phone with NFC",
]

for query in queries:
    parsed = parse_query(query)
    filtered, log = filter_products(df, parsed["hard"])
    print("\nQUERY:", query)
    print("PARSED:", parsed)
    print("ELIGIBLE:", len(filtered))
    print("FILTER LOG:", log)

print("\n5G COUNTS:")
print(df["5G"].value_counts(dropna=False))

print("\nWATER RESISTANCE:")
print(df["Water Resistance"].value_counts(dropna=False))

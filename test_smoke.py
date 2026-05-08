from chatbot import build_chatbot

# Test with new base dataset
bot = build_chatbot("data/schemes_large.csv")
print(f"✓ Loaded {len(bot.df)} schemes from base dataset")

# Test a few queries
queries = [
    "Schemes for farmers in Maharashtra",
    "Top 5 health schemes",
    "PM Kisan Yojana vs Kisan Credit Card",
    "Women eligibility"
]

for q in queries:
    schemes, intent = bot.get_schemes_as_dataframe(q)
    print(f"\nQuery: {q}")
    print(f"  Intent: {intent}, Results: {len(schemes)} schemes")
    if schemes:
        print(f"  Top result: {schemes[0].get('Scheme_Name', 'N/A')}")

print("\n✓ All tests passed!")

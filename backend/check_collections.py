"""
Check budget collections and the completed document.
"""

from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_ROLE_KEY")
)

print("=" * 80)
print("BUDGET COLLECTIONS")
print("=" * 80)

# Get all budget collections
budgets_result = supabase.table("budgets").select("id, name, created_at").order("created_at", desc=True).execute()

print(f"\nFound {len(budgets_result.data)} budget collections:\n")
for budget in budgets_result.data:
    print(f"ID: {budget['id']}")
    print(f"Name: {budget['name']}")
    print(f"Created: {budget['created_at']}")
    print("-" * 80)

print("\n" + "=" * 80)
print("COMPLETED DOCUMENT")
print("=" * 80)

# Get the completed document
doc_result = supabase.table("budget_documents").select(
    "id, file_name, budget_id, processing_status"
).eq("processing_status", "completed").execute()

if doc_result.data:
    doc = doc_result.data[0]
    print(f"\nCompleted Document:")
    print(f"ID: {doc['id']}")
    print(f"Name: {doc['file_name']}")
    print(f"Current Budget ID: {doc['budget_id']}")

    # Get chunk count
    chunks_result = supabase.table("budget_chunks").select("id", count="exact").eq("document_id", doc['id']).execute()
    print(f"Number of chunks: {chunks_result.count}")

    # Get current budget name
    current_budget = supabase.table("budgets").select("name").eq("id", doc['budget_id']).single().execute()
    print(f"Current Collection: {current_budget.data['name']}")
else:
    print("\nNo completed documents found")

print("\n" + "=" * 80)

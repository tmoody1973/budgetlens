"""
Move a document and all its chunks to a different budget collection.
"""

from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_ROLE_KEY")
)

# Document to move
DOCUMENT_ID = "20922bf1-824a-4080-b471-682d7e3cb9aa"

# Target collection
TARGET_BUDGET_ID = "18a4b6b2-e896-45b5-87d3-1401ba2083e6"  # City of Milwaukee 2026 Budget

print("=" * 80)
print("MOVE DOCUMENT TO DIFFERENT COLLECTION")
print("=" * 80)
print()

# Get document info
doc_result = supabase.table("budget_documents").select("id, file_name, budget_id").eq("id", DOCUMENT_ID).single().execute()
document = doc_result.data

# Get current collection name
current_budget = supabase.table("budgets").select("name").eq("id", document["budget_id"]).single().execute()

# Get target collection name
target_budget = supabase.table("budgets").select("name").eq("id", TARGET_BUDGET_ID).single().execute()

print(f"Document: {document['file_name']}")
print(f"Current Collection: {current_budget.data['name']}")
print(f"Target Collection: {target_budget.data['name']}")
print()

# Get chunk count
chunks_result = supabase.table("budget_chunks").select("id", count="exact").eq("document_id", DOCUMENT_ID).execute()
chunk_count = chunks_result.count

print(f"Number of chunks to move: {chunk_count}")
print()

print("This will:")
print(f"  1. Update document record to point to new collection")
print(f"  2. Update all {chunk_count} chunks to point to new collection")
print()

# Update document
print("Updating document record...", end=" ")
supabase.table("budget_documents").update({"budget_id": TARGET_BUDGET_ID}).eq("id", DOCUMENT_ID).execute()
print("✅")

# Update all chunks
print(f"Updating {chunk_count} chunks...", end=" ")
supabase.table("budget_chunks").update({"budget_id": TARGET_BUDGET_ID}).eq("document_id", DOCUMENT_ID).execute()
print("✅")

print()
print("=" * 80)
print("MOVE COMPLETED SUCCESSFULLY")
print("=" * 80)
print()
print(f"Document '{document['file_name']}' and all {chunk_count} chunks")
print(f"have been moved to '{target_budget.data['name']}'")
print()

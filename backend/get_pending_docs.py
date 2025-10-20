"""
Get full details of pending documents for processing.
"""

from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_ROLE_KEY")
)

# Get pending documents
result = supabase.table("budget_documents").select(
    "id, file_name, file_url, budget_id, processing_status"
).eq("processing_status", "pending").order("created_at").execute()

print("Pending documents ready for processing:")
print("=" * 80)
for doc in result.data:
    print(f"\nDocument ID: {doc['id']}")
    print(f"File Name: {doc['file_name']}")
    print(f"Budget ID: {doc['budget_id']}")
    print(f"File URL: {doc['file_url']}")
    print("-" * 80)

from supabase import create_client
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create Supabase client
supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_ROLE_KEY")
)

# Query the budget_documents table to see all documents
result = supabase.table("budget_documents").select("id, file_name, processing_status, processing_error, created_at").order("created_at", desc=True).limit(10).execute()

print("\nRecent documents:")
print("-" * 100)
for doc in result.data:
    error = doc.get('processing_error', '')
    error_msg = f" | Error: {error[:50]}..." if error else ""
    print(f"ID: {doc['id'][:8]}... | File: {doc['file_name'][:30]:30} | Status: {doc['processing_status']:10} | Created: {doc['created_at']}{error_msg}")

# Check if there are any chunks in the vector database
chunks_result = supabase.table("budget_chunks").select("id, document_id", count="exact").limit(1).execute()
print(f"\nTotal chunks in vector database: {chunks_result.count}")

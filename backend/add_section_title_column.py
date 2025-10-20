"""
Add section_title column to budget_chunks table.
"""

from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()

supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_ROLE_KEY")
)

print("Adding section_title column to budget_chunks table...")

# Execute SQL to add the column
sql = """
ALTER TABLE budget_chunks
ADD COLUMN IF NOT EXISTS section_title TEXT;
"""

try:
    result = supabase.rpc('exec_sql', {'sql': sql}).execute()
    print("✅ Successfully added section_title column!")
except Exception as e:
    # If RPC doesn't exist, we'll need to use the Supabase dashboard or a different method
    print(f"Note: {e}")
    print("\nPlease add the column manually in Supabase dashboard:")
    print("1. Go to Supabase dashboard -> Table Editor")
    print("2. Select 'budget_chunks' table")
    print("3. Click 'Add Column'")
    print("4. Name: section_title")
    print("5. Type: text")
    print("6. Default value: NULL")
    print("7. Click 'Save'")

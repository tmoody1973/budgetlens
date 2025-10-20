"""
Bulk re-enrichment script for existing document chunks.

This script:
1. Finds all chunks in the database that are missing metadata
2. Uses Gemini AI to extract metadata (department, section_title, category)
3. Updates the chunks with the new metadata

This is much faster than full reprocessing because it skips:
- Downloading PDFs
- LLMWhisperer text extraction (saves 2-5 minutes per document)
- Chunking
- Embedding generation

It only runs the AI metadata extraction on existing chunks.
"""

import os
from dotenv import load_dotenv
from supabase import create_client
from google import genai
import json
import time

# Load environment variables
load_dotenv()

# Create Supabase client
supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_ROLE_KEY")
)

# Create Gemini client
gemini_client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def extract_metadata_for_chunk(content: str) -> dict:
    """
    Use Gemini AI to extract metadata from a chunk.

    Returns dict with: department, section_title, category
    """
    try:
        # Skip very short chunks
        if len(content) < 50:
            return {"department": None, "section_title": None, "category": None}

        prompt = f"""Analyze this budget document excerpt and extract structured metadata.

TEXT:
{content[:800]}

Extract the following information (respond ONLY with valid JSON):
{{
  "department": "name of government department/agency mentioned (or null)",
  "section_title": "main section/topic heading (or null)",
  "category": "one of: operating, capital, personnel, equipment, revenue, grants, other (or null)"
}}"""

        response = gemini_client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        metadata_text = response.text.strip()

        # Parse JSON and clean markdown if present
        if metadata_text.startswith("```"):
            metadata_text = metadata_text.split("```")[1]
            if metadata_text.startswith("json"):
                metadata_text = metadata_text[4:]
            metadata_text = metadata_text.strip()

        metadata = json.loads(metadata_text)

        return {
            "department": metadata.get("department"),
            "section_title": metadata.get("section_title"),
            "category": metadata.get("category")
        }

    except Exception as e:
        print(f"  ⚠️  Error extracting metadata: {e}")
        return {"department": None, "section_title": None, "category": None}


def reenrich_all_chunks():
    """
    Find all chunks missing metadata and enrich them.
    """
    print("=" * 80)
    print("BULK CHUNK RE-ENRICHMENT SCRIPT")
    print("=" * 80)
    print()

    # Get all chunks that are missing metadata (where category is null)
    print("📊 Fetching chunks that need metadata enrichment...")
    result = supabase.table("budget_chunks").select(
        "id, content, department, category"
    ).is_("category", "null").execute()

    chunks = result.data
    total_chunks = len(chunks)

    print(f"Found {total_chunks} chunks that need metadata enrichment")
    print()

    if total_chunks == 0:
        print("✅ All chunks already have metadata! Nothing to do.")
        return

    # Show what will happen
    print(f"This will:")
    print(f"  - Analyze {total_chunks} chunks with Gemini AI")
    print(f"  - Extract department, section_title, and category for each")
    print(f"  - Update the database with the new metadata")
    print(f"  - Estimated time: ~{total_chunks * 2} seconds ({total_chunks * 2 / 60:.1f} minutes)")
    print()

    print()
    print("🚀 Starting enrichment process...")
    print()

    # Process each chunk
    enriched_count = 0
    failed_count = 0

    for i, chunk in enumerate(chunks, 1):
        chunk_id = chunk["id"]
        content = chunk["content"]

        print(f"[{i}/{total_chunks}] Processing chunk {chunk_id[:8]}...", end=" ")

        try:
            # Extract metadata
            metadata = extract_metadata_for_chunk(content)

            # Update chunk in database
            update_data = {}
            if metadata["department"]:
                update_data["department"] = metadata["department"]
            if metadata["category"]:
                update_data["category"] = metadata["category"]

            # Try to add section_title if the column exists
            try:
                if metadata["section_title"]:
                    update_data["section_title"] = metadata["section_title"]
            except:
                pass  # Column doesn't exist yet, skip it

            if update_data:
                supabase.table("budget_chunks").update(update_data).eq("id", chunk_id).execute()
                enriched_count += 1
                print(f"✅ {metadata.get('category', 'none')}")
            else:
                print("⚪ no metadata extracted")

            # Rate limiting - be nice to Gemini API
            time.sleep(1)

        except Exception as e:
            print(f"❌ Error: {e}")
            failed_count += 1

    print()
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Total chunks processed: {total_chunks}")
    print(f"Successfully enriched: {enriched_count}")
    print(f"Failed: {failed_count}")
    print(f"Skipped (no metadata): {total_chunks - enriched_count - failed_count}")
    print()
    print("✅ Bulk re-enrichment complete!")


if __name__ == "__main__":
    reenrich_all_chunks()

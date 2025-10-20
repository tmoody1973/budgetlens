"""
Document processing tools for the Document Processor Agent.

Handles PDF uploads, text extraction, chunking, embedding generation, and vector storage.
"""

import os
import re
import tempfile
import requests
from typing import Dict, List, Any, Optional
from google.adk.tools import ToolContext
from unstract.llmwhisperer import LLMWhispererClientV2


# Lazy initialization of LLMWhisperer client
_llmwhisperer_client: Optional[LLMWhispererClientV2] = None


def get_llmwhisperer_client() -> LLMWhispererClientV2:
    """Get or create LLMWhisperer client instance."""
    global _llmwhisperer_client
    if _llmwhisperer_client is None:
        api_key = os.getenv("LLMWHISPERER_API_KEY")
        base_url = os.getenv("LLMWHISPERER_BASE_URL", "")  # Use empty string for default
        if not api_key:
            raise ValueError("LLMWHISPERER_API_KEY must be set in environment")
        # Initialize with API key and optional base URL
        _llmwhisperer_client = LLMWhispererClientV2(
            base_url=base_url,
            api_key=api_key
        )
    return _llmwhisperer_client


def download_pdf_from_url(
    tool_context: ToolContext,
    file_url: str
) -> Dict[str, Any]:
    """
    Download a PDF file from a URL.

    Args:
        file_url: Public URL of the PDF file

    Returns:
        Dict containing file data as bytes
    """
    try:
        response = requests.get(file_url, timeout=60)
        response.raise_for_status()

        return {
            "success": True,
            "file_data": response.content,
            "file_size": len(response.content)
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error downloading PDF: {str(e)}"
        }


def upload_to_supabase_storage(
    tool_context: ToolContext,
    file_data: bytes,
    file_name: str,
    bucket_name: str = "budgets"
) -> Dict[str, Any]:
    """
    Upload a file to Supabase Storage.

    Args:
        file_data: Binary file data
        file_name: Name for the uploaded file
        bucket_name: Storage bucket name (default: "budgets")

    Returns:
        Dict containing upload status and file URL
    """
    try:
        from tools.budget_tools import get_supabase_client
        supabase = get_supabase_client()

        # Upload to Supabase Storage
        result = supabase.storage.from_(bucket_name).upload(
            file_name,
            file_data,
            file_options={"content-type": "application/pdf"}
        )

        # Get public URL
        file_url = supabase.storage.from_(bucket_name).get_public_url(file_name)

        return {
            "success": True,
            "file_url": file_url,
            "file_name": file_name,
            "bucket": bucket_name
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error uploading to Supabase Storage: {str(e)}"
        }


def process_with_llmwhisperer(
    tool_context: ToolContext,
    file_data: bytes,
    file_name: str,
    mode: str = "high_quality",
    pages_to_extract: str = ""
) -> Dict[str, Any]:
    """
    Process a PDF document with LLMWhisperer to extract text.

    Args:
        file_data: Binary PDF file data
        file_name: Name of the file
        mode: Processing mode ("native_text", "form", "table", "high_quality")
              Default: "high_quality" for best text extraction from budget documents
        pages_to_extract: Pages to extract (e.g., "1-5,7,21-") or empty for all

    Returns:
        Dict containing extracted text and metadata
    """
    try:
        client = get_llmwhisperer_client()

        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
            tmp_file.write(file_data)
            tmp_path = tmp_file.name

        try:
            # Configure whisper parameters (correct v2 API)
            whisper_params = {
                "mode": mode,  # native_text, low_cost, high_quality, or form
                "output_mode": "layout_preserving",
                "page_seperator": "<<<PAGE_BREAK>>>",  # Note: API uses 'seperator' not 'separator'
                "wait_for_completion": True,
                "wait_timeout": 300  # 5 minutes
            }

            # Add pages filter if specified
            if pages_to_extract:
                whisper_params["pages_to_extract"] = pages_to_extract

            # Process the document
            result = client.whisper(
                file_path=tmp_path,
                **whisper_params
            )

            # Extract the text and metadata (v2 API returns 'extraction' object)
            extraction = result.get("extraction", {})
            extracted_text = extraction.get("result_text", "")
            metadata = extraction.get("metadata", {})

            return {
                "success": True,
                "text": extracted_text,
                "metadata": metadata,
                "whisper_hash": result.get("whisper_hash", ""),
                "page_count": metadata.get("page_count", 0),
                "processing_time": metadata.get("processing_time_seconds", 0),
                "mode": mode
            }

        finally:
            # Clean up temporary file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error processing document with LLMWhisperer: {str(e)}"
        }


def extract_budget_metadata(
    tool_context: ToolContext,
    text: str,
    file_name: str
) -> Dict[str, Any]:
    """
    Extract metadata from budget document text.

    Attempts to identify jurisdiction, year, budget type, and total amount.

    Args:
        text: Extracted document text
        file_name: Original file name

    Returns:
        Dict containing extracted metadata
    """
    metadata = {
        "jurisdiction": None,
        "year": None,
        "budget_type": "operating",  # Default
        "total_amount": None
    }

    try:
        # Extract year (look for 4-digit years, preferring recent ones)
        year_matches = re.findall(r'\b(20[0-9]{2})\b', text[:2000])
        if year_matches:
            # Take the most common year
            metadata["year"] = int(max(set(year_matches), key=year_matches.count))

        # Extract jurisdiction from common patterns
        jurisdiction_patterns = [
            r'(?:City|County|State)\s+of\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:City|County|State)',
            r'([A-Z][a-z]+)\s+Budget'
        ]

        for pattern in jurisdiction_patterns:
            match = re.search(pattern, text[:1000])
            if match:
                metadata["jurisdiction"] = match.group(1).strip()
                break

        # Detect budget type
        text_lower = text[:2000].lower()
        if "capital" in text_lower:
            metadata["budget_type"] = "capital"
        elif "proposed" in text_lower:
            metadata["budget_type"] = "proposed"
        elif "approved" in text_lower or "adopted" in text_lower:
            metadata["budget_type"] = "approved"

        # Extract total amount (look for large numbers near "total" or "budget")
        amount_patterns = [
            r'(?:total|budget)[\s:]+\$?\s*([\d,]+(?:\.\d{2})?)\s*(?:million|billion)?',
            r'\$\s*([\d,]+(?:\.\d{2})?)\s*(?:million|billion)'
        ]

        for pattern in amount_patterns:
            match = re.search(pattern, text[:3000], re.IGNORECASE)
            if match:
                amount_str = match.group(1).replace(',', '')
                amount = float(amount_str)

                # Convert to actual amount if million/billion mentioned
                if 'million' in text[max(0, match.start()-20):match.end()+20].lower():
                    amount *= 1_000_000
                elif 'billion' in text[max(0, match.start()-20):match.end()+20].lower():
                    amount *= 1_000_000_000

                metadata["total_amount"] = int(amount)
                break

        # Fallback: extract from filename
        if not metadata["jurisdiction"]:
            # Try to get jurisdiction from filename
            name_parts = file_name.replace('_', ' ').replace('-', ' ').split()
            metadata["jurisdiction"] = ' '.join(name_parts[:2]) if len(name_parts) >= 2 else name_parts[0]

        return {
            "success": True,
            "metadata": metadata
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error extracting metadata: {str(e)}"
        }


def chunk_document(
    tool_context: ToolContext,
    text: str,
    chunk_size: int = 1000,
    overlap: int = 200
) -> Dict[str, Any]:
    """
    Split document into semantic chunks.

    Attempts to preserve department boundaries and page breaks.

    Args:
        text: Document text to chunk
        chunk_size: Target size for each chunk (default: 1000 chars)
        overlap: Overlap between chunks (default: 200 chars)

    Returns:
        Dict containing list of chunks with metadata
    """
    try:
        # Split by page breaks
        pages = text.split('<<<PAGE_BREAK>>>')

        chunks = []
        chunk_id = 0

        for page_num, page_text in enumerate(pages, start=1):
            if not page_text.strip():
                continue

            # Try to detect departments/sections (look for all-caps headers)
            section_pattern = r'\n([A-Z][A-Z\s]+(?:DEPARTMENT|BUDGET|FUND|PROGRAM))\s*\n'
            sections = re.split(section_pattern, page_text)

            current_chunk = ""
            current_department = None

            for i, section in enumerate(sections):
                # Check if this is a department header
                if i % 2 == 1:  # Headers are at odd indices after split
                    current_department = section.strip()
                    continue

                # Process content
                content = section.strip()
                if not content:
                    continue

                # Split long sections into smaller chunks
                if len(content) > chunk_size:
                    # Split by paragraphs
                    paragraphs = content.split('\n\n')

                    for para in paragraphs:
                        if len(current_chunk) + len(para) < chunk_size:
                            current_chunk += para + "\n\n"
                        else:
                            # Save current chunk
                            if current_chunk:
                                chunks.append({
                                    "id": chunk_id,
                                    "content": current_chunk.strip(),
                                    "page_number": page_num,
                                    "department": current_department
                                })
                                chunk_id += 1

                            # Start new chunk with overlap
                            if overlap > 0 and current_chunk:
                                overlap_text = current_chunk[-overlap:]
                                current_chunk = overlap_text + para + "\n\n"
                            else:
                                current_chunk = para + "\n\n"

                    # Add remaining text
                    if current_chunk:
                        chunks.append({
                            "id": chunk_id,
                            "content": current_chunk.strip(),
                            "page_number": page_num,
                            "department": current_department
                        })
                        chunk_id += 1
                        current_chunk = ""
                else:
                    # Add to current chunk
                    current_chunk += content + "\n\n"

                    if len(current_chunk) >= chunk_size:
                        chunks.append({
                            "id": chunk_id,
                            "content": current_chunk.strip(),
                            "page_number": page_num,
                            "department": current_department
                        })
                        chunk_id += 1
                        current_chunk = ""

            # Save any remaining chunk
            if current_chunk:
                chunks.append({
                    "id": chunk_id,
                    "content": current_chunk.strip(),
                    "page_number": page_num,
                    "department": current_department
                })
                chunk_id += 1

        return {
            "success": True,
            "chunks": chunks,
            "count": len(chunks)
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error chunking document: {str(e)}"
        }


def enrich_chunks_with_metadata(
    tool_context: ToolContext,
    chunks: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Use Gemini AI to extract structured metadata from each chunk.

    This adds semantic understanding to chunks by identifying:
    - Department/agency (e.g., "Fire Department", "Public Works")
    - Section title (e.g., "Capital Budget", "Personnel Costs")
    - Category (e.g., "operating", "capital", "personnel", "equipment")

    Args:
        chunks: List of chunk dictionaries with 'content' field

    Returns:
        Dict containing chunks with enriched metadata
    """
    try:
        from google import genai
        import json

        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        enriched_chunks = []

        for i, chunk in enumerate(chunks):
            # Skip if content is too short
            if len(chunk["content"]) < 50:
                enriched_chunks.append(chunk)
                continue

            try:
                # Create a prompt for Gemini to extract metadata
                prompt = f"""Analyze this budget document excerpt and extract structured metadata.

TEXT:
{chunk["content"][:800]}

Extract the following information (respond ONLY with valid JSON):
{{
  "department": "name of government department/agency mentioned (or null)",
  "section_title": "main section/topic heading (or null)",
  "category": "one of: operating, capital, personnel, equipment, revenue, grants, other (or null)"
}}

Rules:
- For department: Look for department names like "Fire", "Police", "Public Works", etc.
- For section_title: Look for headings or section names
- For category: Classify based on the type of budget item discussed
- Use null if information is not clearly present
- Respond with ONLY the JSON object, no other text"""

                # Call Gemini to extract metadata
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt
                )

                # Parse the JSON response
                metadata_text = response.text.strip()

                # Remove markdown code blocks if present
                if metadata_text.startswith("```"):
                    metadata_text = metadata_text.split("```")[1]
                    if metadata_text.startswith("json"):
                        metadata_text = metadata_text[4:]
                    metadata_text = metadata_text.strip()

                metadata = json.loads(metadata_text)

                # Update chunk with AI-extracted metadata (prefer AI over rule-based)
                if metadata.get("department"):
                    chunk["department"] = metadata["department"]
                if metadata.get("section_title"):
                    chunk["section_title"] = metadata["section_title"]
                chunk["category"] = metadata.get("category")

                enriched_chunks.append(chunk)

            except Exception as e:
                # If metadata extraction fails for this chunk, keep original
                logger.warning(f"Failed to extract metadata for chunk {i}: {e}")
                enriched_chunks.append(chunk)

        return {
            "success": True,
            "chunks": enriched_chunks,
            "count": len(enriched_chunks)
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error enriching chunks with metadata: {str(e)}"
        }


def generate_embeddings(
    tool_context: ToolContext,
    chunks: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Generate vector embeddings for document chunks using Gemini.

    Args:
        chunks: List of chunk dictionaries with 'content' field

    Returns:
        Dict containing chunks with embeddings added
    """
    try:
        from google import genai

        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

        # Generate embeddings for all chunks (one at a time)
        embeddings_list = []

        for chunk in chunks:
            response = client.models.embed_content(
                model="models/text-embedding-004",
                contents=chunk["content"]  # Changed from 'content' to 'contents'
            )
            embeddings_list.append(response.embeddings[0].values)

        # Add embeddings to chunks
        for i, chunk in enumerate(chunks):
            chunk["embedding"] = embeddings_list[i]

        return {
            "success": True,
            "chunks": chunks,
            "count": len(chunks),
            "embedding_dimension": len(embeddings_list[0]) if embeddings_list else 0
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error generating embeddings: {str(e)}"
        }


def store_in_vector_db(
    tool_context: ToolContext,
    budget_id: str,
    document_id: str,
    chunks: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Store document chunks with embeddings in Supabase pgvector.

    Args:
        budget_id: UUID of the budget collection
        document_id: UUID of the budget_documents record
        chunks: List of chunks with embeddings

    Returns:
        Dict containing storage status
    """
    try:
        from tools.budget_tools import get_supabase_client
        supabase = get_supabase_client()

        # Prepare records for insertion
        # Only include fields that exist in the budget_chunks table
        records = []
        for chunk in chunks:
            record = {
                "budget_id": budget_id,
                "document_id": document_id,
                "content": chunk["content"],
                "embedding": chunk["embedding"]
            }

            # Add optional fields only if they exist in chunk
            if "page_number" in chunk and chunk["page_number"] is not None:
                record["page_number"] = chunk["page_number"]
            if "department" in chunk and chunk["department"]:
                record["department"] = chunk["department"]
            if "section_title" in chunk and chunk["section_title"]:
                record["section_title"] = chunk["section_title"]
            if "category" in chunk and chunk["category"]:
                record["category"] = chunk["category"]

            records.append(record)

        # Insert in batches of 100
        batch_size = 100
        inserted_count = 0

        for i in range(0, len(records), batch_size):
            batch = records[i:i + batch_size]
            result = supabase.table("budget_chunks").insert(batch).execute()
            inserted_count += len(batch)

        return {
            "success": True,
            "inserted_count": inserted_count,
            "budget_id": budget_id
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error storing in vector database: {str(e)}"
        }


def update_processing_status(
    tool_context: ToolContext,
    document_id: str,
    status: str,
    error_message: Optional[str] = None
) -> Dict[str, Any]:
    """
    Update the processing status of a budget document.

    Args:
        document_id: UUID of the budget_documents record
        status: New status ("pending", "processing", "completed", "failed")
        error_message: Optional error message if status is "failed"

    Returns:
        Dict containing update status
    """
    try:
        from tools.budget_tools import get_supabase_client
        supabase = get_supabase_client()

        update_data = {"processing_status": status}
        if error_message:
            update_data["processing_error"] = error_message

        result = supabase.table("budget_documents").update(update_data).eq("id", document_id).execute()

        return {
            "success": True,
            "document_id": document_id,
            "status": status
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error updating processing status: {str(e)}"
        }

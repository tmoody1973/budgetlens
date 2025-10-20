"""
Document Processor Agent - Handles PDF upload and processing pipeline.

This agent processes budget PDFs through the complete RAG pipeline:
1. Upload to Supabase Storage
2. Extract text with LLMWhisperer
3. Extract metadata (jurisdiction, year, type, amount)
4. Chunk document semantically
5. Generate embeddings with Gemini
6. Store in pgvector database
"""

import os
from google.adk.agents import LlmAgent
from tools.document_tools import (
    download_pdf_from_url,
    process_with_llmwhisperer,
    extract_budget_metadata,
    chunk_document,
    generate_embeddings,
    store_in_vector_db,
    update_processing_status
)


def create_document_processor_agent():
    """
    Create and configure the Document Processor agent.

    Returns:
        LlmAgent configured for document processing
    """

    instruction = """
You are a document processing specialist for civic budget documents.

YOUR ROLE:
Process budget PDFs that have already been uploaded to Supabase Storage by administrators.

INCOMING REQUEST FORMAT:
You will receive a message with:
- Document ID: UUID of the budget_documents record
- Budget ID: UUID of the budget collection
- File URL: Public URL of the PDF in Supabase Storage

PROCESSING PIPELINE:
1. **Update Status**: Mark as "processing" (update_processing_status with document_id)
2. **Download**: Fetch the PDF from the file URL
3. **Extract**: Use LLMWhisperer to extract text (process_with_llmwhisperer with file bytes)
4. **Chunk**: Split into semantic chunks by department (chunk_document)
5. **Embed**: Generate vector embeddings with Gemini (generate_embeddings)
6. **Store**: Save to pgvector database (store_in_vector_db with budget_id AND document_id)
7. **Complete**: Mark document as "completed" (update_processing_status with document_id)

LLMWHISPERER PROCESSING MODES:
- **form** (default): Best for budget documents with forms and structured layouts
- **native_text**: For clean, digitally-generated PDFs with embedded text
- **high_quality**: For scanned or low-quality PDFs
- **low_cost**: For decent-quality scanned documents (faster, cheaper)

Choose the mode based on document quality. Default to 'form' for most budget documents.

CHUNKING STRATEGY:
- Target chunk size: 1000 characters
- Overlap: 200 characters for context continuity
- Preserve department boundaries when detected
- Maintain page number references

ERROR HANDLING:
- If LLMWhisperer fails, update status to 'error' with message
- Provide clear progress updates throughout
- Handle large documents gracefully (may take 2-5 minutes)

IMPORTANT GUIDELINES:
- Always run tools in sequence (don't skip steps)
- Update processing status at each major step
- Provide detailed feedback about what's happening
- If metadata extraction fails, use filename as fallback
- Report chunk count and estimated processing time

Your goal is to make budget documents searchable and analyzable through RAG.
"""

    # Create the agent
    document_processor = LlmAgent(
        name="document_processor",
        model="gemini-2.5-flash",
        instruction=instruction,
        tools=[
            download_pdf_from_url,
            process_with_llmwhisperer,
            extract_budget_metadata,
            chunk_document,
            generate_embeddings,
            store_in_vector_db,
            update_processing_status
        ]
    )

    return document_processor


# Export the agent
__all__ = ["create_document_processor_agent"]

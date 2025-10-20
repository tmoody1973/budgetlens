"""
Direct document processing endpoint (bypasses AG-UI protocol).

This provides a simple HTTP endpoint to trigger document processing
without going through the CopilotKit/AG-UI protocol complexity.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class ProcessDocumentRequest(BaseModel):
    document_id: str
    budget_id: str
    file_url: str


@router.post("/process-document")
async def process_document(request: ProcessDocumentRequest):
    """
    Directly process a document without AG-UI protocol.

    This endpoint triggers the document processing pipeline:
    1. Download PDF from URL
    2. Extract text with LLMWhisperer
    3. Chunk document
    4. Enrich chunks with AI-extracted metadata
    5. Generate embeddings
    6. Store in vector database
    7. Update processing status
    """
    try:
        logger.info(f"Processing document {request.document_id} from {request.file_url}")

        # Process directly with tools (no agent context needed)
        from tools.document_tools import (
            download_pdf_from_url,
            process_with_llmwhisperer,
            chunk_document,
            enrich_chunks_with_metadata,
            generate_embeddings,
            store_in_vector_db,
            update_processing_status
        )

        # We pass None for tool_context since we're not using it in our tool implementations
        ctx = None

        # Step 1: Update status to processing
        logger.info(f"Step 1: Updating status to processing")
        update_processing_status(ctx, request.document_id, "processing")

        # Step 2: Download PDF
        logger.info(f"Step 2: Downloading PDF from {request.file_url}")
        download_result = download_pdf_from_url(ctx, request.file_url)
        if not download_result.get("success"):
            raise Exception(f"Failed to download PDF: {download_result.get('error')}")

        file_data = download_result["file_data"]
        logger.info(f"Downloaded {len(file_data)} bytes")

        # Step 3: Extract text with LLMWhisperer
        logger.info(f"Step 3: Extracting text with LLMWhisperer (this may take 2-5 minutes)")
        extract_result = process_with_llmwhisperer(
            ctx,
            file_data=file_data,
            file_name=request.document_id + ".pdf",
            mode="form"
        )
        if not extract_result.get("success"):
            raise Exception(f"Failed to extract text: {extract_result.get('error')}")

        extracted_text = extract_result["text"]
        page_count = extract_result.get("page_count", 0)
        logger.info(f"Extracted {len(extracted_text)} characters from {page_count} pages")

        # Step 4: Chunk document
        logger.info(f"Step 4: Chunking document")
        chunk_result = chunk_document(ctx, extracted_text, chunk_size=1000, overlap=200)
        if not chunk_result.get("success"):
            raise Exception(f"Failed to chunk document: {chunk_result.get('error')}")

        chunks = chunk_result["chunks"]
        logger.info(f"Created {len(chunks)} chunks")

        # Step 5: Enrich chunks with metadata
        logger.info(f"Step 5: Enriching chunks with AI-extracted metadata (department, category, section)")
        enrich_result = enrich_chunks_with_metadata(ctx, chunks)
        if not enrich_result.get("success"):
            raise Exception(f"Failed to enrich chunks: {enrich_result.get('error')}")

        chunks = enrich_result["chunks"]
        logger.info(f"Enriched {len(chunks)} chunks with metadata")

        # Step 6: Generate embeddings
        logger.info(f"Step 6: Generating embeddings with Gemini")
        embed_result = generate_embeddings(ctx, chunks)
        if not embed_result.get("success"):
            raise Exception(f"Failed to generate embeddings: {embed_result.get('error')}")

        chunks_with_embeddings = embed_result["chunks"]
        logger.info(f"Generated embeddings for {len(chunks_with_embeddings)} chunks")

        # Step 7: Store in vector database
        logger.info(f"Step 7: Storing in vector database")
        store_result = store_in_vector_db(
            ctx,
            budget_id=request.budget_id,
            document_id=request.document_id,
            chunks=chunks_with_embeddings
        )
        if not store_result.get("success"):
            raise Exception(f"Failed to store chunks: {store_result.get('error')}")

        inserted_count = store_result["inserted_count"]
        logger.info(f"Stored {inserted_count} chunks in vector database")

        # Step 8: Update status to completed
        logger.info(f"Step 8: Updating status to completed")
        update_processing_status(ctx, request.document_id, "completed")

        logger.info(f"Document processing completed successfully: {request.document_id}")

        return {
            "success": True,
            "message": "Document processing completed",
            "document_id": request.document_id,
            "stats": {
                "page_count": page_count,
                "chunks_created": inserted_count,
                "text_length": len(extracted_text)
            }
        }

    except Exception as e:
        logger.error(f"Error processing document {request.document_id}: {e}")

        # Try to update status to failed
        try:
            from tools.document_tools import update_processing_status
            from google.adk.tools import ToolContext

            update_processing_status(
                tool_context=ToolContext(),
                document_id=request.document_id,
                status="failed",
                error_message=str(e)
            )
        except:
            pass

        raise HTTPException(
            status_code=500,
            detail=f"Error processing document: {str(e)}"
        )

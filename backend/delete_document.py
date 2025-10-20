"""
Delete document endpoint - removes document and all associated chunks.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import logging
import os
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

logger = logging.getLogger(__name__)

router = APIRouter()

# Create Supabase client
supabase = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_SERVICE_ROLE_KEY")
)


class DeleteDocumentRequest(BaseModel):
    document_id: str


@router.delete("/delete-document/{document_id}")
async def delete_document(document_id: str):
    """
    Delete a document and all associated chunks.

    This performs cascading deletion:
    1. Delete all chunks from budget_chunks table
    2. Delete document record from budget_documents table
    3. Delete file from Supabase Storage (if exists)

    Returns count of deleted chunks and success status.
    """
    try:
        logger.info(f"Deleting document {document_id} and associated chunks")

        # Step 1: Get document info (to get file path for storage deletion)
        doc_result = supabase.table("budget_documents").select("file_url, file_name").eq("id", document_id).single().execute()

        if not doc_result.data:
            raise HTTPException(status_code=404, detail="Document not found")

        document = doc_result.data
        file_url = document.get("file_url")
        file_name = document.get("file_name")

        logger.info(f"Found document: {file_name}")

        # Step 2: Delete all associated chunks
        chunks_result = supabase.table("budget_chunks").delete().eq("document_id", document_id).execute()
        chunks_deleted = len(chunks_result.data) if chunks_result.data else 0

        logger.info(f"Deleted {chunks_deleted} chunks")

        # Step 3: Delete document record
        supabase.table("budget_documents").delete().eq("id", document_id).execute()

        logger.info(f"Deleted document record")

        # Step 4: Delete file from storage (if it exists)
        storage_deleted = False
        if file_url:
            try:
                # Extract the file path from the URL
                # URL format: https://{project}.supabase.co/storage/v1/object/public/budget-documents/{path}
                if "budget-documents/" in file_url:
                    file_path = file_url.split("budget-documents/")[1]
                    supabase.storage.from_("budget-documents").remove([file_path])
                    storage_deleted = True
                    logger.info(f"Deleted file from storage: {file_path}")
            except Exception as storage_error:
                logger.warning(f"Could not delete file from storage: {storage_error}")
                # Don't fail the entire operation if storage deletion fails

        return {
            "success": True,
            "message": f"Successfully deleted document and {chunks_deleted} associated chunks",
            "document_id": document_id,
            "file_name": file_name,
            "chunks_deleted": chunks_deleted,
            "storage_deleted": storage_deleted
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document {document_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error deleting document: {str(e)}"
        )

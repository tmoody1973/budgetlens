"""
Tools package for Budget Explorer agents.
"""

from .budget_tools import (
    search_budget_vector_db,
    get_department_spending,
    compare_budgets,
    explain_budget_term,
    generate_chart_data
)

from .document_tools import (
    upload_to_supabase_storage,
    process_with_llmwhisperer,
    extract_budget_metadata,
    chunk_document,
    generate_embeddings,
    store_in_vector_db,
    update_processing_status
)

from .podcast_tools import (
    analyze_budget_for_stories,
    generate_podcast_script,
    generate_audio_with_elevenlabs,
    create_podcast_metadata,
    store_podcast
)

__all__ = [
    # Budget tools
    "search_budget_vector_db",
    "get_department_spending",
    "compare_budgets",
    "explain_budget_term",
    "generate_chart_data",
    # Document tools
    "upload_to_supabase_storage",
    "process_with_llmwhisperer",
    "extract_budget_metadata",
    "chunk_document",
    "generate_embeddings",
    "store_in_vector_db",
    "update_processing_status",
    # Podcast tools
    "analyze_budget_for_stories",
    "generate_podcast_script",
    "generate_audio_with_elevenlabs",
    "create_podcast_metadata",
    "store_podcast"
]

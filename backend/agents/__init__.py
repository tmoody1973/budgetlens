"""
Agents package for Budget Explorer.
"""

from .budget_analyzer import create_budget_analyzer_agent, get_user_type_instruction
from .document_processor import create_document_processor_agent
from .podcast_generator import create_podcast_generator_agent
from .chat_orchestrator import (
    create_chat_orchestrator_agent,
    detect_user_type,
    get_agent_context
)

# Create root agent for Google ADK
# This is the main entry point that will be exposed via AG-UI protocol
root_agent = create_chat_orchestrator_agent()

__all__ = [
    "create_budget_analyzer_agent",
    "get_user_type_instruction",
    "create_document_processor_agent",
    "create_podcast_generator_agent",
    "create_chat_orchestrator_agent",
    "detect_user_type",
    "get_agent_context",
    "root_agent"  # Export root agent for FastAPI
]

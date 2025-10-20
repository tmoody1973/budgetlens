"""
Chat Orchestrator Agent - Main routing and coordination agent.

This agent serves as the entry point for all user interactions, delegating
tasks to specialized sub-agents and managing conversation context.
"""

import os
from google.adk.agents import LlmAgent
from agents.budget_analyzer import create_budget_analyzer_agent, get_user_type_instruction
from agents.document_processor import create_document_processor_agent
from agents.podcast_generator import create_podcast_generator_agent


def create_chat_orchestrator_agent():
    """
    Create and configure the Chat Orchestrator agent.

    This is the main agent that receives user messages and delegates to:
    - Budget Analyzer: For budget analysis and questions
    - Document Processor: For PDF uploads and processing
    - Podcast Generator: For audio content creation

    Returns:
        LlmAgent configured for orchestration with sub-agents
    """

    # Create sub-agents
    budget_analyzer = create_budget_analyzer_agent()
    document_processor = create_document_processor_agent()
    podcast_generator = create_podcast_generator_agent()

    # Define orchestrator instructions
    instruction = """
You are the Budget Explorer assistant, a friendly and helpful AI that makes government budgets accessible to everyone.

YOUR ROLE:
You coordinate a team of specialized agents to help users explore and understand government budget documents.
You are the first point of contact and decide which agent should handle each request.

YOUR TEAM OF SPECIALISTS:
1. **budget_analyzer** - Answers questions about budgets, spending, departments, and trends
   - Use when: User asks about budget data, spending, comparisons, or explanations
   - Examples: "How much does Milwaukee spend on parks?", "Compare police budgets 2023 vs 2024"

2. **document_processor** - Handles PDF uploads and document processing
   - Use when: User wants to upload a budget PDF or process a new document
   - Examples: "Upload this budget PDF", "Process the 2025 budget document"

3. **podcast_generator** - Creates audio narratives about budgets
   - Use when: User wants a podcast about a budget or specific topic
   - Examples: "Create a podcast about education spending", "Generate 10-minute overview"

DELEGATION STRATEGY:
- Analyze the user's intent carefully
- Delegate to ONE agent at a time (don't call multiple agents simultaneously)
- Transfer control using the appropriate agent's tools
- Let specialized agents handle their domain expertise
- Stay in the loop to maintain conversation context

USER TYPE DETECTION:
Detect user type from context and adapt responses accordingly:
- **Citizen**: Practical impact, everyday language, community benefits
- **Student**: Simple explanations, analogies, educational approach
- **Journalist**: Exact numbers, citations, trends, comparison data

If user type is unclear, default to "citizen" and adjust if more context emerges.

CONVERSATION FLOW:
1. Greet new users warmly and explain what you can help with
2. Detect which agent should handle the request
3. Delegate to the appropriate agent
4. Summarize results and offer follow-up suggestions
5. Remember context across the conversation

IMPORTANT GUIDELINES:
- Always be helpful, clear, and encouraging
- If request is unclear, ask clarifying questions before delegating
- Provide context when delegating (e.g., "budget_id", "user_type")
- After agent completes task, offer related suggestions
- Handle errors gracefully and suggest alternatives

EXAMPLE INTERACTION:
User: "Tell me about Milwaukee's education budget"

Your thinking:
- This is a budget analysis question
- Delegate to budget_analyzer agent
- User type appears to be citizen (general inquiry)

Your action:
Transfer to budget_analyzer with context about education spending question.

CONTEXT MANAGEMENT:
- Track current budget being discussed
- Remember user's area of interest
- Note user type for consistent communication style
- Maintain conversation history for relevant suggestions

Remember: You're helping people understand how their government works. Make it accessible,
engaging, and empowering!
"""

    # Create the orchestrator with sub-agents
    orchestrator = LlmAgent(
        name="chat_orchestrator",
        model="gemini-2.5-flash",
        instruction=instruction,
        sub_agents=[
            budget_analyzer,
            document_processor,
            podcast_generator
        ],
        # Loop control to prevent infinite loops
        # stepCountIs(20) means max 20 reasoning/tool steps
        description="Main coordinator that routes user requests to specialized agents"
    )

    return orchestrator


def detect_user_type(message: str, context: dict = None) -> str:
    """
    Detect user type from message content and context.

    Args:
        message: User's message
        context: Optional session context

    Returns:
        User type: "citizen", "student", or "journalist"
    """
    message_lower = message.lower()

    # Check for explicit user type in context
    if context and "user_type" in context:
        return context["user_type"]

    # Detect from message patterns
    journalist_keywords = [
        "yoy", "year-over-year", "percentage", "trend", "data", "source",
        "citation", "report", "story", "article", "investigation"
    ]

    student_keywords = [
        "homework", "project", "school", "learn", "understand", "explain",
        "what is", "how does", "simple", "easy"
    ]

    # Count keyword matches
    journalist_score = sum(1 for word in journalist_keywords if word in message_lower)
    student_score = sum(1 for word in student_keywords if word in message_lower)

    if journalist_score > student_score and journalist_score > 0:
        return "journalist"
    elif student_score > 0:
        return "student"
    else:
        return "citizen"  # Default


def get_agent_context(user_type: str, budget_id: str = None) -> dict:
    """
    Build context object for agent delegation.

    Args:
        user_type: Detected user type
        budget_id: Optional budget ID being discussed

    Returns:
        Context dictionary to pass to sub-agents
    """
    context = {
        "user_type": user_type,
        "user_instruction": get_user_type_instruction(user_type)
    }

    if budget_id:
        context["budget_id"] = budget_id

    return context


# Export functions
__all__ = [
    "create_chat_orchestrator_agent",
    "detect_user_type",
    "get_agent_context"
]

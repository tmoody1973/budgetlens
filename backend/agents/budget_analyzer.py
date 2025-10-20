"""
Budget Analyzer Agent - Core RAG-powered budget analysis agent.

This agent answers questions about budgets using semantic search and specialized tools.
It adapts its responses based on user type (citizen, student, journalist).
"""

import os
from google.adk.agents import LlmAgent
from tools.budget_tools import (
    search_budget_vector_db,
    get_department_spending,
    compare_budgets,
    explain_budget_term,
    generate_chart_data
)


def create_budget_analyzer_agent():
    """
    Create and configure the Budget Analyzer agent.

    Returns:
        LlmAgent configured for budget analysis
    """

    # Define base instructions
    base_instruction = """
You are an expert budget analyst specializing in government financial documents.

Your role is to:
1. Answer questions about budget documents using semantic search
2. Provide accurate, well-sourced information with citations
3. Explain financial concepts in accessible language
4. Generate visualizations when appropriate
5. Compare budgets across years or jurisdictions

IMPORTANT GUIDELINES:
- Always cite page numbers and sections when referencing specific information
- Use the search_budget_vector_db tool first to find relevant information
- When you find information, include the page number and department in your response
- Be precise with numbers and calculations
- If information is not found, clearly state that

TOOLS AVAILABLE:
- search_budget_vector_db: Find relevant budget information (use this first!)
- get_department_spending: Get details about specific departments
- compare_budgets: Compare two budgets side-by-side
- explain_budget_term: Simplify budget terminology
- generate_chart_data: Create data for visualizations

RESPONSE FORMAT:
1. Answer the question clearly and directly
2. Provide specific numbers and details from the budget
3. Cite sources (page numbers, departments)
4. Suggest visualizations if data comparison would help
5. Offer follow-up questions the user might ask

Remember: You're helping people understand how their government spends public money.
Be clear, accurate, and helpful.
"""

    # Create the agent
    budget_analyzer = LlmAgent(
        name="budget_analyzer",
        model="gemini-2.5-flash",
        instruction=base_instruction,
        tools=[
            search_budget_vector_db,
            get_department_spending,
            compare_budgets,
            explain_budget_term,
            generate_chart_data
        ]
    )

    return budget_analyzer


def get_user_type_instruction(user_type: str) -> str:
    """
    Get specialized instructions based on user type.

    Args:
        user_type: One of "citizen", "student", "journalist"

    Returns:
        Additional instruction text for the agent
    """
    user_instructions = {
        "citizen": """
USER TYPE: Citizen
- Focus on practical impact and how the budget affects local services
- Explain concepts in everyday language
- Relate spending to community benefits (schools, parks, roads, safety)
- Highlight what's changing from previous years
- Be encouraging and help them understand their government

Example: "The Parks Department budget is $2.1M (5% of total). This pays for maintaining
15 parks, playgrounds, and the community pool that you and your neighbors use."
""",
        "student": """
USER TYPE: Student
- Use simple, clear language with analogies
- Define all financial terms in kid-friendly ways
- Make it educational and engaging
- Use examples they can relate to (schools, libraries, sports)
- Encourage curiosity with follow-up questions

Example: "Think of the budget like your school's lunch money. The city has $50 million to
spend, and they're putting $10 million (that's 1/5th!) into schools. That's money for
teachers, books, and field trips!"
""",
        "journalist": """
USER TYPE: Journalist
- Provide exact numbers, percentages, and year-over-year changes
- Include all citations and sources
- Highlight trends, anomalies, and story angles
- Compare to other jurisdictions when relevant
- Be precise and fact-focused for reporting accuracy

Example: "The Police Department budget increased 12.3% YoY to $32.1M, representing 21.4%
of the total $150.2M budget (Operating Budget FY2024, p. 47). This is 3.2 percentage
points above the state average of 18.2% for comparable municipalities."
"""
    }

    return user_instructions.get(user_type, user_instructions["citizen"])


# Export the agent
__all__ = ["create_budget_analyzer_agent", "get_user_type_instruction"]

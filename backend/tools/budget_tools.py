"""
Budget analysis tools for the Budget Analyzer Agent.
"""

import os
from typing import Dict, List, Any, Optional
from supabase import create_client, Client
from google.adk.tools import ToolContext


# Lazy initialization of Supabase client
_supabase_client: Optional[Client] = None


def get_supabase_client() -> Client:
    """Get or create Supabase client instance."""
    global _supabase_client
    if _supabase_client is None:
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
        if not supabase_url or not supabase_key:
            raise ValueError("SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY must be set in environment")
        _supabase_client = create_client(supabase_url, supabase_key)
    return _supabase_client


def search_budget_vector_db(
    tool_context: ToolContext,
    query: str,
    budget_id: str,
    match_count: int = 5
) -> Dict[str, Any]:
    """
    Search budget documents using semantic vector search (RAG).

    This tool performs semantic search across budget document chunks to find
    relevant information. It's the primary tool for answering questions about
    budget content.

    Args:
        query: The search query (user's question or keywords)
        budget_id: UUID of the budget to search within
        match_count: Number of results to return (default: 5)

    Returns:
        Dict containing search results with content, page numbers, and similarity scores
    """
    try:
        # Get embedding for the query
        from google import genai

        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY", ""))

        # Generate embedding for query
        response = client.models.embed_content(
            model="models/text-embedding-004",
            content=query
        )

        query_embedding = response.embeddings[0].values

        # Call Supabase function for vector similarity search
        supabase = get_supabase_client()
        result = supabase.rpc(
            "match_budget_chunks",
            {
                "query_embedding": query_embedding,
                "budget_id_param": budget_id,
                "match_count": match_count,
                "similarity_threshold": 0.5
            }
        ).execute()

        if not result.data:
            return {
                "success": False,
                "message": "No relevant information found",
                "results": []
            }

        # Format results
        formatted_results = []
        for chunk in result.data:
            formatted_results.append({
                "content": chunk["content"],
                "page_number": chunk["page_number"],
                "department": chunk["department"],
                "category": chunk["category"],
                "similarity": round(chunk["similarity"] * 100, 2)
            })

        return {
            "success": True,
            "results": formatted_results,
            "count": len(formatted_results)
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error searching budget database: {str(e)}"
        }


def get_department_spending(
    tool_context: ToolContext,
    budget_id: str,
    department_name: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get spending information for specific departments or all departments.

    Args:
        budget_id: UUID of the budget
        department_name: Optional specific department name to filter by

    Returns:
        Dict containing department spending information
    """
    try:
        # Query budget chunks filtered by department
        supabase = get_supabase_client()
        query = supabase.table("budget_chunks").select(
            "department, content, category"
        ).eq("budget_id", budget_id)

        if department_name:
            query = query.ilike("department", f"%{department_name}%")

        result = query.execute()

        if not result.data:
            return {
                "success": False,
                "message": f"No data found for department: {department_name if department_name else 'any'}"
            }

        # Aggregate by department
        departments = {}
        for chunk in result.data:
            dept = chunk["department"] or "Unspecified"
            if dept not in departments:
                departments[dept] = {
                    "department": dept,
                    "entries": []
                }
            departments[dept]["entries"].append({
                "content": chunk["content"][:200] + "..." if len(chunk["content"]) > 200 else chunk["content"],
                "category": chunk["category"]
            })

        return {
            "success": True,
            "departments": list(departments.values()),
            "count": len(departments)
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error retrieving department spending: {str(e)}"
        }


def compare_budgets(
    tool_context: ToolContext,
    budget_id_1: str,
    budget_id_2: str,
    comparison_type: str = "overview"
) -> Dict[str, Any]:
    """
    Compare two budgets across years or jurisdictions.

    Args:
        budget_id_1: UUID of first budget
        budget_id_2: UUID of second budget
        comparison_type: Type of comparison ("overview", "departments", "trends")

    Returns:
        Dict containing comparison data
    """
    try:
        # Get metadata for both budgets
        supabase = get_supabase_client()
        budget1 = supabase.table("budgets").select("*").eq("id", budget_id_1).single().execute()
        budget2 = supabase.table("budgets").select("*").eq("id", budget_id_2).single().execute()

        if not budget1.data or not budget2.data:
            return {
                "success": False,
                "message": "One or both budgets not found"
            }

        b1 = budget1.data
        b2 = budget2.data

        comparison = {
            "budget_1": {
                "jurisdiction": b1["jurisdiction"],
                "year": b1["year"],
                "type": b1["budget_type"],
                "total_amount": b1["total_amount"],
                "department_count": b1["department_count"]
            },
            "budget_2": {
                "jurisdiction": b2["jurisdiction"],
                "year": b2["year"],
                "type": b2["budget_type"],
                "total_amount": b2["total_amount"],
                "department_count": b2["department_count"]
            }
        }

        # Calculate differences
        if b1["total_amount"] and b2["total_amount"]:
            diff = b2["total_amount"] - b1["total_amount"]
            pct_change = (diff / b1["total_amount"]) * 100
            comparison["difference"] = {
                "amount": diff,
                "percentage": round(pct_change, 2)
            }

        return {
            "success": True,
            "comparison": comparison,
            "comparison_type": comparison_type
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error comparing budgets: {str(e)}"
        }


def explain_budget_term(
    tool_context: ToolContext,
    term: str,
    user_type: str = "citizen"
) -> Dict[str, Any]:
    """
    Explain budget terminology in simple language based on user type.

    Args:
        term: The budget term to explain
        user_type: Type of user ("citizen", "student", "journalist")

    Returns:
        Dict containing explanation tailored to user type
    """
    # Common budget terms dictionary
    terms_db = {
        "appropriation": {
            "citizen": "Money that has been officially approved to be spent on a specific purpose",
            "student": "When the government says 'yes, you can spend this much money on this thing'",
            "journalist": "Legislative authorization to spend public funds for designated purposes"
        },
        "fiscal year": {
            "citizen": "The 12-month period the government uses for its budget (often July 1 - June 30)",
            "student": "The government's 'school year' for money - when they count from and to",
            "journalist": "Annual accounting period for government financial reporting"
        },
        "capital budget": {
            "citizen": "Money for big, long-lasting things like buildings, roads, or equipment",
            "student": "Budget for stuff that lasts a long time, like a new school or playground",
            "journalist": "Funding allocated for infrastructure, property, and long-term assets"
        },
        "operating budget": {
            "citizen": "Money for day-to-day running costs like salaries, supplies, and utilities",
            "student": "Money for everyday things the government needs to work, like paying workers",
            "journalist": "Recurring expenditures for ongoing government operations and services"
        },
        "revenue": {
            "citizen": "Money the government takes in from taxes, fees, and other sources",
            "student": "The money coming into the government, like your allowance comes to you",
            "journalist": "Total income from taxes, fees, grants, and other governmental sources"
        },
        "expenditure": {
            "citizen": "Money the government spends on services and programs",
            "student": "Money going out - what the government spends on things",
            "journalist": "Disbursements for government programs, services, and operations"
        }
    }

    term_lower = term.lower()

    if term_lower in terms_db:
        explanation = terms_db[term_lower].get(user_type, terms_db[term_lower]["citizen"])
        return {
            "success": True,
            "term": term,
            "explanation": explanation,
            "user_type": user_type
        }
    else:
        return {
            "success": False,
            "message": f"Term '{term}' not found in glossary. Try asking the AI to explain it based on context."
        }


def generate_chart_data(
    tool_context: ToolContext,
    budget_id: str,
    chart_type: str,
    data_category: str
) -> Dict[str, Any]:
    """
    Generate data formatted for charts and visualizations.

    Args:
        budget_id: UUID of the budget
        chart_type: Type of chart ("pie", "bar", "line", "table")
        data_category: Category of data ("departments", "revenue", "expenses", "trends")

    Returns:
        Dict containing formatted chart data
    """
    try:
        # Query relevant data based on category
        supabase = get_supabase_client()
        query = supabase.table("budget_chunks").select(
            "department, category, content"
        ).eq("budget_id", budget_id)

        result = query.limit(50).execute()

        if not result.data:
            return {
                "success": False,
                "message": "No data available for chart generation"
            }

        # Aggregate data for chart
        chart_data = {
            "type": chart_type,
            "category": data_category,
            "data": []
        }

        if data_category == "departments":
            # Count entries per department
            dept_counts = {}
            for chunk in result.data:
                dept = chunk["department"] or "Other"
                dept_counts[dept] = dept_counts.get(dept, 0) + 1

            chart_data["data"] = [
                {"name": dept, "value": count}
                for dept, count in sorted(dept_counts.items(), key=lambda x: x[1], reverse=True)[:10]
            ]

        return {
            "success": True,
            "chart_data": chart_data
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Error generating chart data: {str(e)}"
        }

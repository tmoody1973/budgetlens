"""
Test script for Budget Analyzer Agent.

This script tests the Budget Analyzer agent and its tools.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents import create_budget_analyzer_agent, get_user_type_instruction


def test_agent_creation():
    """Test that the agent can be created successfully."""
    print("🧪 Testing Budget Analyzer Agent Creation...")

    try:
        agent = create_budget_analyzer_agent()
        print(f"✅ Agent created successfully: {agent.name}")
        print(f"   Model: {agent.model}")
        print(f"   Tools: {len(agent.tools)} tools configured")

        # List tools
        for i, tool in enumerate(agent.tools, 1):
            tool_name = tool.__name__ if hasattr(tool, '__name__') else str(tool)
            print(f"   {i}. {tool_name}")

        return True
    except Exception as e:
        print(f"❌ Error creating agent: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_user_type_instructions():
    """Test user type instruction generation."""
    print("\n🧪 Testing User Type Instructions...")

    user_types = ["citizen", "student", "journalist"]

    for user_type in user_types:
        instruction = get_user_type_instruction(user_type)
        print(f"\n📋 {user_type.upper()} mode:")
        print(f"   Length: {len(instruction)} characters")
        print(f"   Preview: {instruction[:100]}...")


def test_tools_import():
    """Test that tools can be imported."""
    print("\n🧪 Testing Tools Import...")

    try:
        from tools import (
            search_budget_vector_db,
            get_department_spending,
            compare_budgets,
            explain_budget_term,
            generate_chart_data
        )

        tools = [
            search_budget_vector_db,
            get_department_spending,
            compare_budgets,
            explain_budget_term,
            generate_chart_data
        ]

        print(f"✅ All {len(tools)} tools imported successfully")

        for tool in tools:
            print(f"   - {tool.__name__}: {tool.__doc__.split('.')[0].strip()}")

        return True
    except Exception as e:
        print(f"❌ Error importing tools: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_environment_variables():
    """Test that required environment variables are set."""
    print("\n🧪 Testing Environment Variables...")

    required_vars = [
        "SUPABASE_URL",
        "SUPABASE_SERVICE_ROLE_KEY",
        "GEMINI_API_KEY"
    ]

    all_set = True
    for var in required_vars:
        value = os.getenv(var)
        if value:
            # Mask the value for security
            masked = value[:8] + "..." if len(value) > 8 else "***"
            print(f"   ✅ {var}: {masked}")
        else:
            print(f"   ❌ {var}: NOT SET")
            all_set = False

    return all_set


def main():
    """Run all tests."""
    print("=" * 60)
    print("🚀 Budget Analyzer Agent Test Suite")
    print("=" * 60)

    results = []

    # Test 1: Environment variables
    results.append(("Environment Variables", test_environment_variables()))

    # Test 2: Tools import
    results.append(("Tools Import", test_tools_import()))

    # Test 3: Agent creation
    results.append(("Agent Creation", test_agent_creation()))

    # Test 4: User type instructions
    test_user_type_instructions()
    results.append(("User Type Instructions", True))

    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")

    print(f"\n🎯 Result: {passed}/{total} tests passed")

    if passed == total:
        print("✨ All tests passed! Budget Analyzer Agent is ready.")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

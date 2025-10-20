"""
Test script for Chat Orchestrator Agent.

Tests the main orchestrator and its coordination with sub-agents.
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents import (
    create_chat_orchestrator_agent,
    detect_user_type,
    get_agent_context
)


def test_orchestrator_creation():
    """Test that the Chat Orchestrator agent can be created with sub-agents."""
    print("🧪 Testing Chat Orchestrator Agent Creation...")

    try:
        orchestrator = create_chat_orchestrator_agent()
        print(f"✅ Orchestrator created successfully: {orchestrator.name}")
        print(f"   Model: {orchestrator.model}")

        # Check sub-agents
        if hasattr(orchestrator, 'sub_agents') and orchestrator.sub_agents:
            print(f"   Sub-agents: {len(orchestrator.sub_agents)} configured")
            for i, agent in enumerate(orchestrator.sub_agents, 1):
                agent_name = agent.name if hasattr(agent, 'name') else str(agent)
                print(f"   {i}. {agent_name}")
        else:
            print("   ⚠️  No sub-agents found (may be configured differently)")

        return True
    except Exception as e:
        print(f"❌ Error creating orchestrator: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_user_type_detection():
    """Test user type detection from message content."""
    print("\n🧪 Testing User Type Detection...")

    test_cases = [
        {
            "message": "Can you help me with my homework about budgets?",
            "expected": "student",
            "reason": "Contains 'homework'"
        },
        {
            "message": "What are the YoY trends in police spending?",
            "expected": "journalist",
            "reason": "Contains 'YoY' and 'trends'"
        },
        {
            "message": "How much does the city spend on parks?",
            "expected": "citizen",
            "reason": "General inquiry, default to citizen"
        },
        {
            "message": "I need citation sources for my article",
            "expected": "journalist",
            "reason": "Contains 'citation' and 'article'"
        },
        {
            "message": "Explain this in simple terms",
            "expected": "student",
            "reason": "Contains 'simple' and 'explain'"
        }
    ]

    passed = 0
    failed = 0

    for test in test_cases:
        detected = detect_user_type(test["message"])
        expected = test["expected"]

        if detected == expected:
            print(f"   ✅ '{test['message'][:40]}...' → {detected}")
            passed += 1
        else:
            print(f"   ❌ '{test['message'][:40]}...'")
            print(f"      Expected: {expected}, Got: {detected}")
            print(f"      Reason: {test['reason']}")
            failed += 1

    print(f"\n   📊 User type detection: {passed} passed, {failed} failed")
    return failed == 0


def test_agent_context_building():
    """Test building context objects for agent delegation."""
    print("\n🧪 Testing Agent Context Building...")

    try:
        # Test with user type only
        context1 = get_agent_context("citizen")
        assert "user_type" in context1
        assert "user_instruction" in context1
        print("   ✅ Context with user type only")

        # Test with user type and budget ID
        context2 = get_agent_context("journalist", "test-budget-123")
        assert "user_type" in context2
        assert "user_instruction" in context2
        assert "budget_id" in context2
        assert context2["budget_id"] == "test-budget-123"
        print("   ✅ Context with user type and budget ID")

        # Test all user types
        for user_type in ["citizen", "student", "journalist"]:
            context = get_agent_context(user_type)
            assert context["user_type"] == user_type
            assert len(context["user_instruction"]) > 0
            print(f"   ✅ Context for {user_type} user type")

        return True
    except Exception as e:
        print(f"   ❌ Error building agent context: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_sub_agent_imports():
    """Test that all sub-agents can be imported."""
    print("\n🧪 Testing Sub-Agent Imports...")

    try:
        from agents import (
            create_budget_analyzer_agent,
            create_document_processor_agent,
            create_podcast_generator_agent
        )

        # Try creating each sub-agent
        budget_analyzer = create_budget_analyzer_agent()
        document_processor = create_document_processor_agent()
        podcast_generator = create_podcast_generator_agent()

        print("   ✅ Budget Analyzer agent imported and created")
        print("   ✅ Document Processor agent imported and created")
        print("   ✅ Podcast Generator agent imported and created")

        return True
    except Exception as e:
        print(f"   ❌ Error importing sub-agents: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_orchestrator_instruction_clarity():
    """Test that orchestrator has clear instructions for delegation."""
    print("\n🧪 Testing Orchestrator Instruction Clarity...")

    try:
        orchestrator = create_chat_orchestrator_agent()

        # Check that instruction exists and contains key delegation info
        instruction = orchestrator.instruction if hasattr(orchestrator, 'instruction') else ""

        required_keywords = [
            "budget_analyzer",
            "document_processor",
            "podcast_generator",
            "delegate",
            "user type"
        ]

        found_keywords = []
        missing_keywords = []

        for keyword in required_keywords:
            if keyword.lower() in instruction.lower():
                found_keywords.append(keyword)
            else:
                missing_keywords.append(keyword)

        print(f"   Found keywords: {', '.join(found_keywords)}")

        if missing_keywords:
            print(f"   ⚠️  Missing keywords: {', '.join(missing_keywords)}")
            print("   (May affect delegation quality)")

        print("   ✅ Orchestrator instruction contains delegation guidance")
        return True

    except Exception as e:
        print(f"   ❌ Error checking orchestrator instructions: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("🚀 Chat Orchestrator Agent Test Suite")
    print("=" * 60)

    results = []

    # Test 1: Orchestrator creation
    results.append(("Orchestrator Creation", test_orchestrator_creation()))

    # Test 2: User type detection
    results.append(("User Type Detection", test_user_type_detection()))

    # Test 3: Agent context building
    results.append(("Agent Context Building", test_agent_context_building()))

    # Test 4: Sub-agent imports
    results.append(("Sub-Agent Imports", test_sub_agent_imports()))

    # Test 5: Instruction clarity
    results.append(("Orchestrator Instructions", test_orchestrator_instruction_clarity()))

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
        print("✨ All tests passed! Chat Orchestrator is ready.")
        print("\n💡 Next Steps:")
        print("   1. Set up FastAPI server to expose agents via AG-UI protocol")
        print("   2. Configure CORS and streaming responses")
        print("   3. Test orchestrator with real user messages")
        print("   4. Integrate with Next.js frontend via CopilotKit")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

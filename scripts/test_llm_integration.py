#!/usr/bin/env python3
"""
Test LLM integration and capabilities
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging
import json
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_llm_availability():
    """Test if LLM integration is working"""
    try:
        from services.ai_orchestrator.llm_orchestrator import LLMOrchestrator
        
        # Test basic orchestrator
        orchestrator = LLMOrchestrator(
            name="TestOrchestrator",
            description="Testing LLM integration",
            model="gpt-3.5-turbo",
            temperature=0.0
        )
        
        status = orchestrator.get_status()
        print(f"🔍 LLM Orchestrator Status:")
        print(json.dumps(status, indent=2))
        
        if status['llm_available']:
            print("✅ LLM is available and ready!")
            
            # Test a simple LLM call
            test_context = {
                'test': True,
                'message': 'This is a test of the LLM integration'
            }
            
            test_goal = "Respond with a JSON object containing 'status': 'working' and 'message': 'LLM integration test successful'"
            
            result = orchestrator.orchestrate_workflow(test_context, test_goal)
            
            print(f"\n🧪 LLM Test Result:")
            print(json.dumps(result, indent=2))
            
            return True
        else:
            print("⚠️  LLM not available - running in fallback mode")
            print("This could be due to:")
            print("- Missing OpenAI API key")
            print("- Missing LLM packages") 
            print("- Network connectivity issues")
            
            # Test fallback functionality
            test_context = {
                'test': True,
                'bug': 'testing fallback mode'
            }
            
            test_goal = "Analyze this context and provide recommendations"
            
            result = orchestrator.orchestrate_workflow(test_context, test_goal)
            
            print(f"\n🔄 Fallback Test Result:")
            print(json.dumps(result, indent=2))
            
            return False
            
    except Exception as e:
        print(f"❌ Error testing LLM integration: {e}")
        return False


def test_specialized_orchestrators():
    """Test the specialized orchestrators"""
    try:
        from services.ai_orchestrator.llm_orchestrator import (
            create_bug_fix_orchestrator,
            create_user_activation_orchestrator
        )
        
        print("\n🔧 Testing Bug Fix Orchestrator:")
        bug_orchestrator = create_bug_fix_orchestrator()
        
        bug_context = {
            'files_changed': ['services/payment.py', 'tests/test_payment.py'],
            'bug_description': 'Fixed payment validation logic',
            'severity': 'medium'
        }
        
        bug_result = bug_orchestrator.orchestrate_workflow(
            bug_context, 
            "Determine the best testing strategy for this bug fix"
        )
        
        print("Bug Fix Analysis:")
        print(json.dumps(bug_result, indent=2))
        
        print("\n👤 Testing User Activation Orchestrator:")
        user_orchestrator = create_user_activation_orchestrator()
        
        user_context = {
            'user_id': 'test-123',
            'name': 'Test User',
            'user_type': 'business',
            'location': 'US/California'
        }
        
        user_result = user_orchestrator.orchestrate_workflow(
            user_context,
            "Create a personalized activation experience for this user"
        )
        
        print("User Activation Analysis:")
        print(json.dumps(user_result, indent=2))
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing specialized orchestrators: {e}")
        return False


def test_direct_llm_call():
    """Test direct LLM API call"""
    try:
        from services.ai_orchestrator.llm_orchestrator import LLMOrchestrator
        
        orchestrator = LLMOrchestrator(
            name="DirectTestOrchestrator",
            description="Testing direct LLM calls"
        )
        
        if orchestrator.is_llm_available:
            print("\n🎯 Testing Direct LLM Call:")
            
            system_prompt = "You are a helpful assistant that provides concise, structured responses."
            user_prompt = "Explain in one sentence what makes an AI automation platform valuable for businesses."
            
            response = orchestrator.call_llm(system_prompt, user_prompt)
            
            print(f"LLM Response: {response}")
            return True
        else:
            print("\n⚠️  Skipping direct LLM test - LLM not available")
            return False
            
    except Exception as e:
        print(f"❌ Error with direct LLM call: {e}")
        return False


def main():
    """Run all LLM integration tests"""
    print("🤖 AI Automation Platform - LLM Integration Test")
    print("=" * 50)
    
    # Check environment
    api_key = os.getenv('OPENAI_API_KEY')
    if api_key and api_key != 'your_openai_api_key_here':
        print("✅ OpenAI API key is configured")
    else:
        print("⚠️  OpenAI API key not configured - will use fallback mode")
    
    # Run tests
    tests_passed = 0
    total_tests = 3
    
    if test_llm_availability():
        tests_passed += 1
    
    if test_specialized_orchestrators():
        tests_passed += 1
        
    if test_direct_llm_call():
        tests_passed += 1
    
    print("\n" + "=" * 50)
    print(f"🎯 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("🎉 All LLM integration tests passed!")
        print("\n📋 Next steps:")
        print("1. Deploy updated containers with LLM packages")
        print("2. Configure OpenAI API key in environment")
        print("3. Run LLM-enhanced workflows")
    elif tests_passed > 0:
        print("⚠️  Some tests passed - partial functionality available")
        print("Check API key configuration and package installation")
    else:
        print("❌ All tests failed - check configuration")
        
    return tests_passed == total_tests


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
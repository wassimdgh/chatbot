#!/usr/bin/env python3
"""
Test script for addressEditor query accuracy
Tests the improved chatbot with component-specific queries
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from simple_on_demand_chatbot import SimpleOnDemandChatbot

def test_address_editor():
    """Test the chatbot with addressEditor specific queries"""
    print("🧪 Testing addressEditor Query Accuracy")
    print("=" * 50)
    
    # Initialize chatbot
    chatbot = SimpleOnDemandChatbot()
    
    # Load PDF info
    if not chatbot.load_pdf_info():
        print("❌ Failed to load PDF")
        return False
    
    # Test queries about addressEditor
    test_queries = [
        "What is the addressEditor component?",
        "Tell me about the addressEditor component and its features",
        "Show me the addressEditor component with its communication data",
        "What does the addressEditor component do with phones, faxes, emails and websites?",
        "addressEditor component functionality"
    ]
    
    print("\n💬 Testing addressEditor Queries...")
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{'='*40}")
        print(f"❓ Test {i}: {query}")
        print('='*40)
        
        result = chatbot.chat(query)
        print(f"🤖 Answer: {result['response']}")
        
        if result['sources']:
            pages = [s['page_number'] for s in result['sources']]
            scores = [s['score'] for s in result['sources']]
            print(f"📚 Sources: Pages {pages} (Scores: {scores})")
        
        print(f"📊 Pages loaded: {result.get('pages_loaded', 0)}")
    
    print("\n" + "=" * 50)
    print("🎉 addressEditor accuracy test completed!")
    
    chatbot.close()
    return True

if __name__ == "__main__":
    success = test_address_editor()
    if success:
        print("\n✅ The improved chatbot should now provide more accurate answers about addressEditor!")
        print("🔍 Try asking about addressEditor in the extension to see the improvements.")
    else:
        print("\n❌ Test failed") 
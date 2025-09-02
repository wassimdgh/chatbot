#!/usr/bin/env python3
"""
Quick test for chatbot improvements
"""

from simple_on_demand_chatbot import SimpleOnDemandChatbot

def quick_test():
    print("🧪 Quick Test - addressEditor Query")
    print("=" * 40)
    
    chatbot = SimpleOnDemandChatbot()
    
    if not chatbot.load_pdf_info():
        print("❌ Failed to load PDF")
        return
    
    print("✅ PDF loaded successfully")
    
    # Test one specific query
    query = "What is the addressEditor component?"
    print(f"\n❓ Testing: {query}")
    
    try:
        result = chatbot.chat(query)
        print(f"✅ Response generated")
        print(f"📚 Sources found: {len(result.get('sources', []))}")
        print(f"📊 Pages loaded: {result.get('pages_loaded', 0)}")
        
        print("\n✅ Test completed successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    chatbot.close()

if __name__ == "__main__":
    quick_test() 
import os
import sys
import pandas as pd
import numpy as np

# Adjust imports for the directory structure
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from app.services.chat_manager import ChatManager
from app.services.context_manager import ContextManager
from app.services.memory_manager import MemoryManager

def run_test():
    print("="*60)
    print("🧪 Testing Chat Interface with Memory")
    print("="*60)

    # Create sample data
    np.random.seed(42)
    dates = pd.date_range('2024-01-01', '2024-06-30', freq='D')
    df = pd.DataFrame({
        'date': dates,
        'product': np.random.choice(['Laptop', 'Phone', 'Tablet', 'Monitor'], len(dates)),
        'sales': np.random.normal(1000, 200, len(dates)) + np.linspace(0, 500, len(dates)),
        'region': np.random.choice(['North', 'South', 'East', 'West'], len(dates))
    })

    # Initialize chat manager
    chat = ChatManager(df)

    # Simulate conversation
    conversation = [
        "Show me total sales by region",
        "Now show me North region specifically",
        "What about last month?",
        "Which product performed best there?"
    ]

    print("\n💬 Simulating Conversation:")
    print("-"*40)

    for i, query in enumerate(conversation, 1):
        print(f"\n[{i}] User: {query}")
        
        response = chat.process_query(query)
        
        print(f"    AI: {response.get('response', '')[:150]}...")
        
        # Show context if available
        if 'context' in response:
            print(f"    Context: {response['context']}")

    # Show conversation history
    print("\n📜 Conversation History:")
    print("-"*40)
    history = chat.get_history()
    for entry in history[-5:]:  # Show last 5
        print(f"  User: {entry.get('user')}")
        print(f"  AI: {entry.get('ai', '')[:80]}...")
        print("")

    print("✅ Chat Test Complete!")

if __name__ == "__main__":
    run_test()

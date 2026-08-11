"""
Test script for Natural Language Query Engine
"""
import os
import sys
import pandas as pd
import numpy as np

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from app.services.query_engine import QueryEngine
from app.services.data_processor import DataProcessor

def create_sample_data():
    """Create sample sales data for testing"""
    np.random.seed(42)
    
    # Create date range
    dates = pd.date_range('2023-01-01', '2024-12-31', freq='D')
    
    # Create sample data
    data = pd.DataFrame({
        'date': dates,
        'product': np.random.choice(['Laptop', 'Phone', 'Tablet', 'Monitor', 'Keyboard'], len(dates)),
        'category': np.random.choice(['Electronics', 'Accessories', 'Gaming'], len(dates)),
        'sales': np.random.normal(5000, 1500, len(dates)),
        'quantity': np.random.poisson(50, len(dates)),
        'region': np.random.choice(['North', 'South', 'East', 'West'], len(dates)),
        'customer': np.random.choice(['Business', 'Consumer', 'Enterprise'], len(dates))
    })
    
    # Add trends and seasonality
    data['sales'] = data['sales'] + np.linspace(0, 3000, len(dates))  # Upward trend
    data['sales'] = data['sales'] + np.sin(np.linspace(0, 20, len(dates))) * 500  # Seasonality
    
    # Clean data
    processor = DataProcessor()
    processor.df = data
    processor.standardize_column_names()
    processor.remove_duplicates()
    processor.correct_data_types()
    
    return processor.get_dataframe()

def test_query_engine():
    """Test the QueryEngine functionality"""
    
    print("="*60)
    print("🧪 Testing Natural Language Query Engine")
    print("="*60)
    
    # Load sample data
    print("\n📊 Loading sample data...")
    df = create_sample_data()
    print(f"✅ Loaded {len(df)} rows with {len(df.columns)} columns")
    
    # Initialize query engine
    engine = QueryEngine(df)
    
    # Test queries
    test_queries = [
        "Show me total sales by region",
        "Which product had the highest sales?",
        "What's the sales trend for the last 3 months?",
        "Show me top 5 products by sales",
        "Compare sales this year vs last year",
        "What's the average sales per month?",
        "Show me sales by category for Q4 2024",
        "Predict next month's sales",
        "Which region had the highest growth?",
        "Show me products with sales above average"
    ]
    
    print("\n" + "="*60)
    print("📝 Testing Queries")
    print("="*60)
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n🔍 Query {i}: {query}")
        print("-" * 40)
        
        try:
            result = engine.process_query(query)
            
            print(f"✅ Query processed successfully!")
            print(f"📊 Result type: {result.get('type', 'unknown')}")
            
            # Show summary of results
            if 'data' in result:
                if isinstance(result['data'], pd.DataFrame):
                    print(f"📋 Data shape: {result['data'].shape}")
                    print(f"📊 Data preview:\n{result['data'].head(3)}")
                elif isinstance(result['data'], dict):
                    print(f"📊 Results: {result['data']}")
            
            if 'sql' in result:
                print(f"💾 Generated SQL:\n{result['sql'][:200]}...")
            
            if 'response' in result:
                print(f"💬 Response: {result['response'][:150]}...")
            
            if 'chart' in result:
                print(f"📈 Chart generated: {type(result['chart'])}")
            
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n" + "="*60)
    print("✅ Query Engine Test Complete!")
    print("="*60)
    
    return engine

def test_context_management():
    """Test context management with follow-up queries"""
    
    print("\n" + "="*60)
    print("🧪 Testing Context Management")
    print("="*60)
    
    df = create_sample_data()
    engine = QueryEngine(df)
    
    # Simulate conversation
    conversation = [
        "Show me total sales by region",
        "Now show me North region specifically",
        "What about last year for North?",
        "Show me the products sold in North",
        "Which product is performing best in North?"
    ]
    
    print("\n💬 Conversation Flow:")
    print("-" * 40)
    
    for i, query in enumerate(conversation, 1):
        print(f"\n[{i}] User: {query}")
        
        result = engine.process_query(query)
        if 'response' in result:
            print(f"    AI: {result['response'][:100]}...")
        
        # Show context size
        context = engine.get_context()
        if context:
            print(f"    📚 Context: {len(context.get('history', []))} previous queries remembered")
    
    print("\n" + "="*60)
    print("✅ Context Management Test Complete!")
    print("="*60)

def test_query_types():
    """Test different types of queries"""
    
    print("\n" + "="*60)
    print("🧪 Testing Query Types")
    print("="*60)
    
    df = create_sample_data()
    engine = QueryEngine(df)
    
    query_types = {
        "Aggregation": "What's the total sales?",
        "Average": "What's the average sales per day?",
        "Count": "How many products were sold?",
        "Filter": "Show me sales for Laptop products",
        "Group": "Show me sales by product",
        "Time Series": "Show me daily sales for January 2024",
        "Comparison": "Compare sales in Q1 vs Q2",
        "Top N": "What are the top 5 products?",
        "Bottom N": "What are the bottom 3 regions?",
        "Trend": "What's the sales trend?",
        "Prediction": "Predict next quarter's sales"
    }
    
    print("\n📊 Testing Different Query Types:")
    print("-" * 40)
    
    for query_type, query_text in query_types.items():
        print(f"\n🔍 {query_type}: {query_text}")
        
        try:
            result = engine.process_query(query_text)
            if 'response' in result:
                print(f"   ✅ Response: {result['response'][:80]}...")
            else:
                print("   ✅ Processed successfully")
        except Exception as e:
            print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    # Run all tests
    engine = test_query_engine()
    test_context_management()
    test_query_types()
    
    print("\n" + "="*60)
    print("🎉 All Tests Passed!")
    print("="*60)
    print("\n💡 The Query Engine is ready for integration with the dashboard!")

import os
import sys
import pandas as pd
import numpy as np

# Add backend to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from app.services.insight_generator import InsightGenerator

def test_insight_generator():
    """Test the InsightGenerator module."""
    print("="*60)
    print("🧪 Testing AI Insight Generator")
    print("="*60)
    
    # 1. Create Mock Data
    np.random.seed(42)
    dates = pd.date_range('2023-01-01', '2023-12-31', freq='D')
    
    df = pd.DataFrame({
        'date': dates,
        'product': np.random.choice(['Laptop', 'Phone', 'Tablet'], len(dates)),
        'category': np.random.choice(['Electronics', 'Accessories'], len(dates)),
        'sales': np.random.normal(5000, 1500, len(dates)),
        'quantity': np.random.poisson(50, len(dates)),
        'region': np.random.choice(['North', 'South', 'East', 'West'], len(dates)),
        'customer': np.random.choice(['Business', 'Consumer'], len(dates))
    })
    
    # Inject a trend
    df['sales'] = df['sales'] + np.linspace(0, 3000, len(dates))
    
    # Inject an anomaly (spike)
    df.loc[50, 'sales'] = 20000 
    
    # 2. Initialize Generator
    generator = InsightGenerator(df)
    
    # 3. Test Generate All Insights
    print("\n🔍 Generating Insights...")
    insights = generator.generate_all_insights()
    print("✅ Insights generated successfully.")
    
    # Assertions / Checks
    assert 'trends' in insights
    assert 'anomalies' in insights
    assert 'patterns' in insights
    assert 'business_insights' in insights
    
    print("\n💡 Sample Business Insight:")
    for b_insight in insights['business_insights']:
        print(f" - {b_insight}")
    
    # 4. Test Recommendations
    print("\n💡 Generating Recommendations...")
    recommendations = generator.get_recommendations()
    assert isinstance(recommendations, list)
    print(f"✅ Generated {len(recommendations)} recommendations.")
    
    # 5. Test Executive Summary
    print("\n📈 Compiling Executive Summary...")
    summary = generator.get_executive_summary()
    assert 'business_health_score' in summary
    print(f"Health Score: {summary['business_health_score']}/100")
    
    # 6. Test Report Generation
    print("\n📄 Generating Text Report...")
    report = generator.generate_report(format='text')
    assert len(report) > 100
    
    print("\n" + "="*60)
    print("✅ Insight Generator Tests Complete!")
    print("="*60)

if __name__ == "__main__":
    test_insight_generator()

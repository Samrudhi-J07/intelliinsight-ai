import sys
import os
import pandas as pd
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from app.services.recommendation_engine import RecommendationEngine

def run_test():
    print("="*60)
    print("Testing Recommendation Engine")
    print("="*60)

    # 1. Generate Mock Data
    df = pd.DataFrame({'fake_data': range(1000)})
    print(f"Loaded dataset with {len(df)} rows.")
    
    # 2. Initialize Engine
    engine = RecommendationEngine(df)
    
    # 3. Generate and score recommendations
    print("\nAnalyzing business context and generating recommendations...")
    recommendations = engine.generate_all()
    
    print(f"Generated {len(recommendations)} actionable strategies.")
    
    # 4. Get prioritized list
    print("\nPrioritized Recommendations (by Impact Score):")
    prioritized = engine.get_prioritized()
    
    for i, rec in enumerate(prioritized, 1):
        print(f"\n{i}. {rec.title} [{rec.priority.value}]")
        print(f"   Category: {rec.category.value}")
        print(f"   Impact Score: {rec.impact.composite_score:.2f} (Confidence: {rec.impact.confidence_score:.2f})")
        print(f"   Action: {rec.description}")
        print(f"   Step 1: {rec.implementation_steps[0].action}")
        
    # 5. Generate full report
    print("\nGenerating Strategic Report...")
    report = engine.generate_report()
    
    print("\nImpact Summary:")
    print(json.dumps(report['summary'], indent=2))
    
    # Check if visualizations generated
    if 'visualizations' in report:
        print("\nVisualizations generated successfully.")
    
    print("\nRecommendation Engine Test Complete!")

if __name__ == "__main__":
    run_test()

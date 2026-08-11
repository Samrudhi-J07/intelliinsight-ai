import sys
import os
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from app.main import get_mock_data
from ml.health_score import HealthScoreSystem

def run_test():
    print("="*60)
    print("Testing Business Health Score System")
    print("="*60)

    # 1. Get Data (Uses expanded wide dataset)
    df = get_mock_data()
    print(f"Loaded expanded dataset with {len(df.columns)} metrics.")
    
    # 2. Initialize System
    engine = HealthScoreSystem(df)
    
    print("\nCalculating weighted Health Score across 5 Pillars...")
    
    # 3. Run Calculation
    score = engine.calculate_health()
    
    print(f"\nOVERALL HEALTH SCORE: {score.overall_score:.1f} / 100")
    
    print("\nPillar Breakdown:")
    for cat in score.categories:
        print(f" - {cat.name} ({cat.weight * 100}% weight): {cat.score:.1f} / 100 [{cat.trend}]")
        
    if score.alerts:
        print("\nCRITICAL ALERTS:")
        for alert in score.alerts:
            print(f"⚠️ {alert}")
    
    print("\nHealth Score Test Complete!")

if __name__ == "__main__":
    run_test()

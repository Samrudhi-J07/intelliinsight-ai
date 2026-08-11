import sys
import os
import json

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from app.main import get_mock_data
from ml.what_if_simulation import SimulationEngine
from app.models.simulation import Scenario

def run_test():
    print("="*60)
    print("Testing What-If Simulation Engine")
    print("="*60)

    # 1. Get Data
    df = get_mock_data()
    print(f"Loaded dataset with {len(df)} records.")
    
    # 2. Initialize Engine
    engine = SimulationEngine(df)
    
    # 3. Create Scenario (Price Increase by 15%, Marketing constant)
    scenario = Scenario(
        name="Q3 Price Hike Simulation",
        variables={'price': 1.15, 'marketing': 1.0},
        impact_metrics=['revenue', 'profit'],
        iterations=2000
    )
    
    print(f"\nRunning {scenario.iterations} Monte Carlo iterations for Scenario: {scenario.name}...")
    
    # 4. Run Simulation
    result = engine.run_simulation(scenario)
    
    print("\nSimulation Complete! Insights:")
    print(json.dumps(result.insights.model_dump(), indent=2))
    
    print(f"\nConfidence Interval Used: {result.confidence_interval * 100}%")
    print("\nSimulation Test Complete!")

if __name__ == "__main__":
    run_test()

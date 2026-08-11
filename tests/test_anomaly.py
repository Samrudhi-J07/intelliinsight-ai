import sys
import os
import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from ml.anomaly_detection import AnomalyDetectionSystem

def run_test():
    print("="*60)
    print("Testing Anomaly Detection System")
    print("="*60)

    # 1. Generate Mock Data with spikes
    np.random.seed(42)
    dates = [datetime.now() - timedelta(hours=i) for i in range(500)][::-1]
    
    # Normal behavior
    base_values = np.random.normal(100, 5, 500)
    
    # Inject massive anomalies
    base_values[100] = 300  # Massive spike
    base_values[250] = 10   # Massive drop
    base_values[450] = 250  # Spike
    
    df = pd.DataFrame({
        'timestamp': dates,
        'metric_value': base_values
    })
    
    print(f"Loaded streaming dataset with {len(df)} records.")
    print("Injected 3 massive anomalies into the data stream.\n")
    
    # 2. Initialize System
    detector = AnomalyDetectionSystem(df)
    
    # 3. Detect anomalies
    print("Running Statistical and Machine Learning Ensemble Detectors...")
    anomalies = detector.detect_all(target_col='metric_value')
    print(f"Caught {len(anomalies)} anomalies in the data stream.")
    
    # 4. Generate Alerts
    print("\nGenerating Actionable Alerts...")
    alerts = detector.generate_alerts(anomalies)
    
    for i, alert in enumerate(alerts, 1):
        print(f"\n[ALERT {i}] {alert.severity.value} Priority")
        print(f"Title: {alert.title}")
        print(f"Message: {alert.message}")
        print(f"Recommended Action: {alert.recommended_actions[0]}")
    
    # 5. Dashboard Report
    print("\nGenerating Anomaly Report...")
    report = detector.generate_report()
    print(json.dumps(report, indent=2))
    
    print("\nAnomaly Detection Test Complete!")

if __name__ == "__main__":
    run_test()

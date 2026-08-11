import sys
import os
import pandas as pd
import numpy as np

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))
from ml.forecasting import ForecastingEngine

def run_test():
    print("="*60)
    print("Testing Forecasting Engine")
    print("="*60)

    # 1. Generate Mock Time Series Data
    np.random.seed(42)
    dates = pd.date_range('2023-01-01', '2024-12-31', freq='D')
    
    # Adding trend and seasonality
    trend = np.linspace(1000, 5000, len(dates))
    seasonality = np.sin(np.linspace(0, 4 * np.pi, len(dates))) * 500
    noise = np.random.normal(0, 200, len(dates))
    
    sales = trend + seasonality + noise
    
    df = pd.DataFrame({
        'date': dates,
        'sales': sales
    })
    
    print(f"Generated {len(df)} days of historical data.")
    
    # 2. Initialize Engine
    engine = ForecastingEngine(df)
    
    # 3. Auto-detect best model
    print("\nRunning Auto-ML Model Selection (Prophet vs XGBoost vs ARIMA)...")
    best_model = engine.auto_detect(date_col='date', target_col='sales')
    
    print(f"\nBest Model Selected: {engine.best_model_name}")
    
    # 4. Forecast next 30 days
    print("\nForecasting next 30 days...")
    forecast_result = engine.forecast(periods=30)
    
    predictions = forecast_result.get_predictions()
    print("\nSample Predictions:")
    print(predictions.head())
    
    # 5. Model Persistence Test
    model_path = os.path.join(os.path.dirname(__file__), '../backend/ml/models/saved_models/best_model.pkl')
    print(f"\nSaving model to {model_path}...")
    engine.save_model(model_path)
    
    print("Forecasting Test Complete!")

if __name__ == "__main__":
    run_test()

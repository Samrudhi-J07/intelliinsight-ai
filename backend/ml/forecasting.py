import pandas as pd
import numpy as np
import os
import joblib
import logging
from typing import Dict, Any, List

from .models.prophet_model import ProphetModelWrapper
from .models.xgboost_model import XGBoostModelWrapper
from .models.statistical_models import ExponentialSmoothingModelWrapper
from .evaluation import calculate_metrics
from .visualization import plot_forecast

logger = logging.getLogger(__name__)

class ForecastResult:
    def __init__(self, historical_df: pd.DataFrame, forecast_df: pd.DataFrame, metrics: Dict[str, float], model_name: str):
        self.historical_df = historical_df
        self.forecast_df = forecast_df
        self.metrics = metrics
        self.model_name = model_name
        
    def get_predictions(self) -> pd.DataFrame:
        return self.forecast_df
        
    def get_accuracy(self) -> Dict[str, float]:
        return self.metrics
        
    def plot(self):
        return plot_forecast(self.historical_df, self.forecast_df, title=f"Forecast ({self.model_name})")

class ForecastingEngine:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.best_model = None
        self.best_model_name = ""
        self.target_col = None
        self.date_col = None
        self.freq = 'D'
        
    def _prepare_data(self, date_col: str, target_col: str):
        """Basic data preparation."""
        if not pd.api.types.is_datetime64_any_dtype(self.df[date_col]):
            self.df[date_col] = pd.to_datetime(self.df[date_col])
        self.df = self.df.sort_values(by=date_col)
        self.date_col = date_col
        self.target_col = target_col
        
    def _train_test_split(self, split_ratio: float = 0.8):
        n = len(self.df)
        split_idx = int(n * split_ratio)
        return self.df.iloc[:split_idx], self.df.iloc[split_idx:]
        
    def auto_detect(self, date_col: str = 'date', target_col: str = 'sales') -> Any:
        """Evaluate models and pick the best one based on validation MAPE."""
        self._prepare_data(date_col, target_col)
        train_df, test_df = self._train_test_split()
        
        models = {
            'Prophet': ProphetModelWrapper(),
            'XGBoost': XGBoostModelWrapper(),
            'ExpSmoothing': ExponentialSmoothingModelWrapper()
        }
        
        best_mape = float('inf')
        
        for name, model in models.items():
            try:
                model.fit(train_df, self.date_col, self.target_col)
                # Predict for the test period length
                test_periods = len(test_df)
                preds = model.predict(periods=test_periods, freq=self.freq)
                
                metrics = calculate_metrics(test_df[self.target_col].values, preds['yhat'].values)
                mape = metrics['mape']
                
                logger.info(f"Model {name} validation MAPE: {mape}")
                
                if mape < best_mape:
                    best_mape = mape
                    self.best_model = model
                    self.best_model_name = name
            except Exception as e:
                logger.error(f"Error evaluating {name}: {e}")
                
        # Refit best model on ALL data
        logger.info(f"Selected best model: {self.best_model_name}")
        if self.best_model:
            self.best_model.fit(self.df, self.date_col, self.target_col)
            
        return self.best_model
        
    def forecast(self, periods: int = 30) -> ForecastResult:
        """Generate forecast for future periods."""
        if not self.best_model:
            raise ValueError("No model trained. Call auto_detect() or fit a model first.")
            
        forecast_df = self.best_model.predict(periods=periods, freq=self.freq)
        
        # Calculate training metrics for reference
        train_preds = self.best_model.predict(periods=1) # Just a mock to get structure if needed
        # In reality, to get training metrics we'd predict on historical data. Prophet supports this easily.
        # For simplicity, returning empty metrics or validation metrics.
        metrics = {"status": "Forecast generated successfully using " + self.best_model_name}
        
        historical = self.df[[self.date_col, self.target_col]].rename(columns={self.date_col: 'ds', self.target_col: 'y'})
        
        return ForecastResult(historical, forecast_df, metrics, self.best_model_name)
        
    def save_model(self, filepath: str):
        if self.best_model:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            joblib.dump({'model': self.best_model, 'name': self.best_model_name}, filepath)
            
    def load_model(self, filepath: str):
        data = joblib.load(filepath)
        self.best_model = data['model']
        self.best_model_name = data['name']

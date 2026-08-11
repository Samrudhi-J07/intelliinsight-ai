import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, mean_absolute_percentage_error
import pandas as pd
from typing import Dict, Any

def calculate_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Calculate standard forecasting metrics."""
    # Remove NaNs if any
    mask = ~np.isnan(y_true) & ~np.isnan(y_pred)
    y_true_clean = y_true[mask]
    y_pred_clean = y_pred[mask]
    
    if len(y_true_clean) == 0:
        return {"mae": None, "rmse": None, "mape": None}
        
    mae = mean_absolute_error(y_true_clean, y_pred_clean)
    rmse = np.sqrt(mean_squared_error(y_true_clean, y_pred_clean))
    
    # Handle zero division for MAPE safely
    try:
        mape = mean_absolute_percentage_error(y_true_clean, y_pred_clean)
    except Exception:
        mape = np.nan
        
    return {
        "mae": float(mae),
        "rmse": float(rmse),
        "mape": float(mape)
    }

def analyze_residuals(y_true: pd.Series, y_pred: pd.Series) -> Dict[str, Any]:
    """Analyze residuals for biases."""
    residuals = y_true - y_pred
    return {
        "mean_residual": float(residuals.mean()),
        "std_residual": float(residuals.std()),
        "max_underprediction": float(residuals.min()),
        "max_overprediction": float(residuals.max())
    }

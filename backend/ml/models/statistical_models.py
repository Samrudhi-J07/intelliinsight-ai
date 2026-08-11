import pandas as pd
import numpy as np
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import warnings

class ExponentialSmoothingModelWrapper:
    def __init__(self, trend='add', seasonal=None, seasonal_periods=None):
        self.trend = trend
        self.seasonal = seasonal
        self.seasonal_periods = seasonal_periods
        self.model = None
        self.results = None
        self.is_fitted = False
        
    def fit(self, df: pd.DataFrame, date_col: str, target_col: str):
        train_df = df.dropna(subset=[target_col]).copy()
        train_df.set_index(date_col, inplace=True)
        y = train_df[target_col]
        
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            # Fallback to no seasonality if too few data points
            if len(y) < 14:
                self.model = ExponentialSmoothing(y, trend='add', seasonal=None)
            else:
                self.model = ExponentialSmoothing(y, trend='add', seasonal='add', seasonal_periods=7)
            self.results = self.model.fit(optimized=True)
            
        self.is_fitted = True
        self.last_date = train_df.index.max()
        return self
        
    def predict(self, periods: int, freq: str = 'D') -> pd.DataFrame:
        if not self.is_fitted:
            raise ValueError("Model not fitted.")
            
        preds = self.results.forecast(periods)
        
        # Exponential Smoothing doesn't provide built-in conf int easily in older statsmodels, we mock it via variance
        std_dev = np.std(self.results.resid) if len(self.results.resid) > 0 else (preds.mean() * 0.1)
        
        future_dates = pd.date_range(start=self.last_date + pd.Timedelta(days=1), periods=periods, freq=freq)
        
        result = pd.DataFrame({
            'ds': future_dates,
            'yhat': preds.values,
            'yhat_lower': preds.values - (1.96 * std_dev),
            'yhat_upper': preds.values + (1.96 * std_dev)
        })
        return result

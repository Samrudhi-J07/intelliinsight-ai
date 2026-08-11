import pandas as pd
import numpy as np
from prophet import Prophet
import logging

logger = logging.getLogger(__name__)

class ProphetModelWrapper:
    def __init__(self, **kwargs):
        self.model = Prophet(**kwargs)
        self.is_fitted = False
        
    def fit(self, df: pd.DataFrame, date_col: str, target_col: str):
        """Fit Prophet model. Requires df to be formatted with 'ds' and 'y'."""
        train_df = df[[date_col, target_col]].rename(columns={date_col: 'ds', target_col: 'y'})
        # Remove NaNs
        train_df = train_df.dropna()
        self.model.fit(train_df)
        self.is_fitted = True
        return self
        
    def predict(self, periods: int, freq: str = 'D') -> pd.DataFrame:
        """Predict future periods."""
        if not self.is_fitted:
            raise ValueError("Model is not fitted yet.")
            
        future = self.model.make_future_dataframe(periods=periods, freq=freq, include_history=False)
        forecast = self.model.predict(future)
        # Return only the future part for predictions
        return forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]

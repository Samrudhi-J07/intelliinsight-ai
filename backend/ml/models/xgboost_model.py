import pandas as pd
import numpy as np
import xgboost as xgb
from typing import List, Tuple

class XGBoostModelWrapper:
    def __init__(self, **kwargs):
        # Default params optimized for speed and accuracy
        params = {
            'objective': 'reg:squarederror', 
            'n_estimators': 300, 
            'learning_rate': 0.05,
            'max_depth': 6,
            'tree_method': 'hist' # Blazing fast histogram-based trees
        }
        params.update(kwargs)
        self.model = xgb.XGBRegressor(**params)
        self.is_fitted = False
        self.features: List[str] = []
        self.date_col = None
        
    def _create_features(self, df: pd.DataFrame, date_col: str) -> pd.DataFrame:
        """Create time series features based on time series index."""
        df = df.copy()
        
        # We assume the date_col is datetime type
        if not pd.api.types.is_datetime64_any_dtype(df[date_col]):
            df[date_col] = pd.to_datetime(df[date_col])
            
        df['dayofweek'] = df[date_col].dt.dayofweek
        df['quarter'] = df[date_col].dt.quarter
        df['month'] = df[date_col].dt.month
        df['year'] = df[date_col].dt.year
        df['dayofyear'] = df[date_col].dt.dayofyear
        df['dayofmonth'] = df[date_col].dt.day
        df['weekofyear'] = df[date_col].dt.isocalendar().week.astype(int)
        
        return df

    def fit(self, df: pd.DataFrame, date_col: str, target_col: str):
        self.date_col = date_col
        df_feat = self._create_features(df, date_col)
        df_feat = df_feat.dropna(subset=[target_col])
        
        self.features = ['dayofweek', 'quarter', 'month', 'year', 'dayofyear', 'dayofmonth', 'weekofyear']
        
        X = df_feat[self.features]
        y = df_feat[target_col]
        
        self.model.fit(X, y)
        self.is_fitted = True
        
        # Store last date to generate future dates
        self.last_date = df_feat[date_col].max()
        return self
        
    def predict(self, periods: int, freq: str = 'D') -> pd.DataFrame:
        if not self.is_fitted:
            raise ValueError("Model not fitted.")
            
        future_dates = pd.date_range(start=self.last_date + pd.Timedelta(days=1), periods=periods, freq=freq)
        future_df = pd.DataFrame({self.date_col: future_dates})
        future_df_feat = self._create_features(future_df, self.date_col)
        
        X_future = future_df_feat[self.features]
        preds = self.model.predict(X_future)
        
        # XGBoost doesn't give confidence intervals natively easily without quantile regression.
        # We will approximate or just return points.
        result = pd.DataFrame({
            'ds': future_dates,
            'yhat': preds,
            'yhat_lower': preds * 0.9, # Mock interval for now
            'yhat_upper': preds * 1.1
        })
        return result

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from typing import Tuple

class StatisticalDetector:
    """Implements basic statistical anomaly detection (Z-Score)."""
    
    def __init__(self, threshold: float = 3.0):
        self.threshold = threshold
        
    def detect(self, series: pd.Series) -> pd.Series:
        """Returns a boolean series where True indicates an anomaly based on Z-score."""
        mean = series.mean()
        std = series.std()
        
        if std == 0:
            return pd.Series(False, index=series.index)
            
        z_scores = np.abs((series - mean) / std)
        return z_scores > self.threshold

class MLDetector:
    """Implements Machine Learning anomaly detection (Isolation Forest)."""
    
    def __init__(self, contamination: float = 0.05):
        self.contamination = contamination
        self.model = IsolationForest(contamination=self.contamination, random_state=42)
        
    def detect(self, df: pd.DataFrame, columns: list) -> pd.Series:
        """Returns a boolean series where True indicates an anomaly."""
        # Handle NaNs for scikit-learn
        clean_df = df[columns].fillna(df[columns].mean())
        
        # Isolation Forest returns -1 for outliers and 1 for inliers
        preds = self.model.fit_predict(clean_df)
        
        return pd.Series(preds == -1, index=df.index)

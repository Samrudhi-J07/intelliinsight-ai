import logging
from typing import Dict, List, Any
import pandas as pd
import numpy as np
from scipy import stats

logger = logging.getLogger(__name__)

class AnomalyDetector:
    """
    Detects anomalies, outliers, spikes, and drops in numeric datasets.
    """
    def __init__(self, df: pd.DataFrame):
        self.df = df
        
    def detect_zscore_anomalies(self, column: str, threshold: float = 3.0) -> List[Dict[str, Any]]:
        """Detect anomalies using the Z-score method."""
        if column not in self.df.columns or not pd.api.types.is_numeric_dtype(self.df[column]):
            return []
            
        series = self.df[column].dropna()
        if len(series) < 2:
            return []
            
        z_scores = np.abs(stats.zscore(series))
        anomalies_idx = np.where(z_scores > threshold)[0]
        
        results = []
        for idx in anomalies_idx:
            val = series.iloc[idx]
            # Use index if datetime, else just row number
            time_ref = series.index[idx] if isinstance(series.index, pd.DatetimeIndex) else int(idx)
            results.append({
                'type': 'zscore_anomaly',
                'column': column,
                'value': float(val),
                'reference': str(time_ref)
            })
            
        return results
        
    def detect_iqr_outliers(self, column: str) -> List[Dict[str, Any]]:
        """Detect outliers using the Interquartile Range (IQR) method."""
        if column not in self.df.columns or not pd.api.types.is_numeric_dtype(self.df[column]):
            return []
            
        series = self.df[column].dropna()
        if len(series) < 4:
            return []
            
        Q1 = series.quantile(0.25)
        Q3 = series.quantile(0.75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers = series[(series < lower_bound) | (series > upper_bound)]
        
        results = []
        for idx, val in outliers.items():
            results.append({
                'type': 'iqr_outlier',
                'column': column,
                'value': float(val),
                'reference': str(idx)
            })
            
        return results

    def find_spikes_and_drops(self, column: str, threshold_pct: float = 0.5) -> Dict[str, List[Dict[str, Any]]]:
        """Find significant period-over-period spikes and drops."""
        if column not in self.df.columns or not pd.api.types.is_numeric_dtype(self.df[column]):
            return {'spikes': [], 'drops': []}
            
        series = self.df[column].dropna()
        if len(series) < 2:
            return {'spikes': [], 'drops': []}
            
        pct_change = series.pct_change()
        
        spikes = pct_change[pct_change > threshold_pct]
        drops = pct_change[pct_change < -threshold_pct]
        
        spike_results = [{'value': float(series.loc[idx]), 'change_pct': float(val), 'reference': str(idx)} for idx, val in spikes.items()]
        drop_results = [{'value': float(series.loc[idx]), 'change_pct': float(val), 'reference': str(idx)} for idx, val in drops.items()]
        
        return {'spikes': spike_results, 'drops': drop_results}
        
    def analyze_all(self) -> Dict[str, Any]:
        """Run all anomaly detection methods on all numeric columns."""
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        report = {}
        
        for col in numeric_cols:
            report[col] = {
                'zscore_anomalies': self.detect_zscore_anomalies(col),
                'iqr_outliers': self.detect_iqr_outliers(col),
                'sudden_changes': self.find_spikes_and_drops(col)
            }
            
        return report

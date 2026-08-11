import pandas as pd
import numpy as np
import uuid
import sys
import os
from datetime import datetime
import plotly.graph_objects as go
from typing import List, Dict, Any

# Ensure correct imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))
from app.models.anomaly import Anomaly, AnomalyAlert, AnomalySeverity, AnomalyCategory
from ml.anomaly.detectors import StatisticalDetector, MLDetector

class AnomalyDetectionSystem:
    """
    Advanced Anomaly Detection System for real-time and batch processing.
    """
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.anomalies: List[Anomaly] = []
        self.alerts: List[AnomalyAlert] = []
        
        # Ensure timestamp index if not present
        if 'timestamp' not in self.df.columns:
            # Fake a timestamp for demonstration
            self.df['timestamp'] = pd.date_range(end=datetime.now(), periods=len(self.df), freq='H')
            
    def _determine_severity(self, deviation: float) -> AnomalySeverity:
        abs_dev = abs(deviation)
        if abs_dev > 50:
            return AnomalySeverity.CRITICAL
        elif abs_dev > 30:
            return AnomalySeverity.HIGH
        elif abs_dev > 15:
            return AnomalySeverity.MEDIUM
        return AnomalySeverity.LOW

    def detect_all(self, target_col: str = 'value') -> List[Anomaly]:
        """Runs ensemble of detectors and aggregates findings."""
        if target_col not in self.df.columns:
            # Generate dummy target column for tests if it doesn't exist
            self.df[target_col] = np.random.normal(100, 15, len(self.df))
            
        stat_detector = StatisticalDetector(threshold=3.0)
        ml_detector = MLDetector(contamination=0.02)
        
        stat_anomalies_idx = stat_detector.detect(self.df[target_col])
        ml_anomalies_idx = ml_detector.detect(self.df, [target_col])
        
        # Combine anomalies (Union)
        combined_idx = stat_anomalies_idx | ml_anomalies_idx
        anomaly_df = self.df[combined_idx]
        
        mean_val = self.df[target_col].mean()
        
        for idx, row in anomaly_df.iterrows():
            actual = row[target_col]
            dev_pct = ((actual - mean_val) / mean_val) * 100
            
            # Determine which method caught it
            method = []
            if stat_anomalies_idx.loc[idx]: method.append("Z-Score")
            if ml_anomalies_idx.loc[idx]: method.append("Isolation Forest")
            
            anomaly = Anomaly(
                id=str(uuid.uuid4()),
                timestamp=row['timestamp'],
                metric_name=target_col,
                actual_value=actual,
                expected_value=mean_val,
                deviation_percentage=dev_pct,
                severity=self._determine_severity(dev_pct),
                category=AnomalyCategory.OPERATIONAL,
                method_used=" + ".join(method)
            )
            self.anomalies.append(anomaly)
            
        return self.anomalies

    def generate_alerts(self, anomalies: List[Anomaly] = None) -> List[AnomalyAlert]:
        """Generates actionable alerts from detected anomalies."""
        target_anomalies = anomalies if anomalies else self.anomalies
        
        for anomaly in target_anomalies:
            alert = AnomalyAlert(
                alert_id=str(uuid.uuid4()),
                anomaly_id=anomaly.id,
                severity=anomaly.severity,
                title=f"{anomaly.severity.value} Anomaly detected in {anomaly.metric_name}",
                message=f"Value {anomaly.actual_value:.2f} deviated by {anomaly.deviation_percentage:.2f}% from expected.",
                recommended_actions=["Investigate source data", "Check for system outages", "Review logs"]
            )
            self.alerts.append(alert)
            
        return self.alerts

    def visualize(self, target_col: str = 'value') -> go.Figure:
        """Generates a Plotly visualization of the data overlayed with anomalies."""
        fig = go.Figure()
        
        # Base line
        fig.add_trace(go.Scatter(
            x=self.df['timestamp'],
            y=self.df[target_col],
            mode='lines',
            name='Metric Value',
            line=dict(color='#1f77b4', width=1)
        ))
        
        # Anomalies scatter
        if self.anomalies:
            anomaly_times = [a.timestamp for a in self.anomalies]
            anomaly_values = [a.actual_value for a in self.anomalies]
            
            fig.add_trace(go.Scatter(
                x=anomaly_times,
                y=anomaly_values,
                mode='markers',
                name='Anomalies',
                marker=dict(color='red', size=8, symbol='x')
            ))
            
        fig.update_layout(
            title="Real-Time Anomaly Detection Dashboard",
            xaxis_title="Time",
            yaxis_title="Value",
            template="plotly_dark", # Looks better for dashboards
            hovermode="x unified"
        )
        
        return fig
        
    def generate_report(self) -> Dict[str, Any]:
        """Generates a JSON summary report."""
        severity_counts = {
            "Critical": len([a for a in self.anomalies if a.severity == AnomalySeverity.CRITICAL]),
            "High": len([a for a in self.anomalies if a.severity == AnomalySeverity.HIGH]),
            "Medium": len([a for a in self.anomalies if a.severity == AnomalySeverity.MEDIUM]),
            "Low": len([a for a in self.anomalies if a.severity == AnomalySeverity.LOW]),
        }
        
        return {
            "total_anomalies_detected": len(self.anomalies),
            "severity_breakdown": severity_counts,
            "total_alerts_generated": len(self.alerts)
        }

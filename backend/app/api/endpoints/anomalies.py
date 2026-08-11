from fastapi import APIRouter
from pydantic import BaseModel
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

from ml.anomaly_detection import AnomalyDetectionSystem

router = APIRouter()

class AnomalyResponse(BaseModel):
    report: dict
    alerts: list
    plotly_json: str

@router.get("/api/anomalies/detect", response_model=AnomalyResponse)
async def detect_anomalies(dataset: str = None):
    from app.main import get_loaded_datasets
    dfs = get_loaded_datasets()
    
    if dataset and dataset in dfs:
        df = dfs[dataset]
    else:
        df = list(dfs.values())[0] if dfs else None
    
    # 2. Run Engine
    detector = AnomalyDetectionSystem(df)
    num_cols = df.select_dtypes(include=[np.number]).columns
    target_col = next((col for col in ['value', 'sales', 'profit'] if col in df.columns), num_cols[0] if len(num_cols) > 0 else df.columns[1])
    
    anomalies = detector.detect_all(target_col=target_col)
    alerts = detector.generate_alerts(anomalies)
    
    # 3. Get outputs
    report = detector.generate_report()
    fig = detector.visualize(target_col=target_col)
    
    alert_dicts = [a.model_dump() for a in alerts]
    # Datetime serialization fix
    for a in alert_dicts:
        a['created_at'] = str(a['created_at'])
    
    return AnomalyResponse(
        report=report,
        alerts=alert_dicts,
        plotly_json=fig.to_json()
    )

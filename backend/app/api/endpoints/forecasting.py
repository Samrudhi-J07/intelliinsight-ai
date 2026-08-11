from fastapi import APIRouter
from pydantic import BaseModel
import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta

from ml.forecasting import ForecastingEngine

router = APIRouter()

class ForecastResponse(BaseModel):
    best_model: str
    accuracy: dict
    forecast_data: list
    plotly_json: str

@router.get("/api/forecasting/run", response_model=ForecastResponse)
async def run_forecast(dataset: str = None):
    from app.main import get_loaded_datasets
    dfs = get_loaded_datasets()
    
    if dataset and dataset in dfs:
        df = dfs[dataset]
    else:
        df = list(dfs.values())[0] if dfs else None
    
    # 2. Run Engine
    try:
        engine = ForecastingEngine(df)
        date_col = next((col for col in ['date', 'Date', 'timestamp'] if col in df.columns), df.columns[0])
        num_cols = df.select_dtypes(include=[np.number]).columns
        
        if len(num_cols) == 0:
            raise ValueError("Dataset has no numeric columns to forecast.")
            
        target_col = next((col for col in ['sales', 'Sales', 'revenue', 'value'] if col in df.columns), num_cols[0])
        
        engine.auto_detect(date_col=date_col, target_col=target_col)
        result = engine.forecast(periods=30)
    except Exception as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail=f"This dataset is not suitable for time-series forecasting. Ensure it has a valid date/time column. (Error: {str(e)})")
    
    # 3. Extract Plotly JSON
    fig = result.plot()
    fig_json = fig.to_json()
    
    # Extract prediction records
    preds = result.get_predictions()
    # Convert dates to string for JSON serialization
    preds['ds'] = preds['ds'].dt.strftime('%Y-%m-%d')
    pred_list = preds.to_dict('records')
    
    return ForecastResponse(
        best_model=result.model_name,
        accuracy=result.metrics,
        forecast_data=pred_list,
        plotly_json=fig_json
    )

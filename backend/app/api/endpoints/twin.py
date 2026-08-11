from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Dict, Any

from app.db.database import get_db
from app.db.models import Dataset
from ml.digital_twin import DigitalTwinSimulation

router = APIRouter()

class SimulationConfig(BaseModel):
    supplier_capacity: int = 5
    supplier_time: int = 2
    mfg_capacity: int = 3
    mfg_time: int = 5
    dist_capacity: int = 4
    dist_time: int = 3
    arrival_rate: float = 1.5
    simulation_time: int = 100

@router.post("/api/twin/simulate")
async def run_digital_twin_simulation(
    config: SimulationConfig,
    db: Session = Depends(get_db)
):
    try:
        # Initialize the digital twin with user config
        twin = DigitalTwinSimulation({
            'supplier_capacity': config.supplier_capacity,
            'supplier_time': config.supplier_time,
            'mfg_capacity': config.mfg_capacity,
            'mfg_time': config.mfg_time,
            'dist_capacity': config.dist_capacity,
            'dist_time': config.dist_time
        })
        
        # Run simulation
        result = twin.run(
            simulation_time=config.simulation_time, 
            arrival_rate=config.arrival_rate,
            total_items=200 # Fixed for now
        )
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

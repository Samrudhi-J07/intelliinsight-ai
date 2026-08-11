from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional

from ml.compliance import ComplianceEngine

router = APIRouter()

class AnonymizeRequest(BaseModel):
    dataset: str
    columns: List[str]
    strategy: str  # 'mask', 'hash', 'drop'

@router.get("/api/compliance/scan")
async def scan_compliance(dataset: str = None):
    from app.main import get_loaded_datasets
    dfs = get_loaded_datasets()
    
    if dataset and dataset in dfs:
        df = dfs[dataset]
    else:
        if not dfs:
            raise HTTPException(status_code=404, detail="No datasets available")
        df = list(dfs.values())[0]
        
    engine = ComplianceEngine(df)
    results = engine.scan_for_pii()
    return results

@router.post("/api/compliance/anonymize")
async def anonymize_data(request: AnonymizeRequest):
    from app.main import get_loaded_datasets
    dfs = get_loaded_datasets()
    
    if request.dataset not in dfs:
        raise HTTPException(status_code=404, detail=f"Dataset {request.dataset} not found")
        
    df = dfs[request.dataset]
    
    if request.strategy not in ['mask', 'hash', 'drop']:
        raise HTTPException(status_code=400, detail="Invalid strategy. Use 'mask', 'hash', or 'drop'.")
        
    engine = ComplianceEngine(df)
    # The anonymize function modifies the DataFrame in-place
    success = engine.anonymize(request.columns, request.strategy)
    
    if success:
        return {"status": "success", "message": f"Successfully applied {request.strategy} to {len(request.columns)} columns."}
    else:
        raise HTTPException(status_code=500, detail="Failed to anonymize data")

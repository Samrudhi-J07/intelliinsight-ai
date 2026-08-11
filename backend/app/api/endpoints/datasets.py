from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
import os
import shutil
import hashlib
import pandas as pd
from datetime import datetime

from app.db.database import get_db
from app.db.models import Dataset
from app.services.audit_service import AuditService

router = APIRouter()

# Directory to save uploaded datasets securely
UPLOAD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../data/uploads'))
os.makedirs(UPLOAD_DIR, exist_ok=True)

def compute_file_hash(filepath: str) -> str:
    sha256_hash = hashlib.sha256()
    with open(filepath, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

@router.post("/api/datasets/upload")
async def upload_dataset(
    file: UploadFile = File(...), 
    db: Session = Depends(get_db)
):
    if not file.filename.endswith(('.csv', '.xlsx', '.xls', '.parquet', '.json')):
        raise HTTPException(status_code=400, detail="Unsupported file format")

    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    safe_filename = f"{timestamp}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, safe_filename)

    try:
        # Simulate chunked streaming write
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        file_size = os.path.getsize(file_path)
        file_hash = compute_file_hash(file_path)
        
        # Check for versioning
        previous = db.query(Dataset).filter(Dataset.original_filename == file.filename).order_by(Dataset.version.desc()).first()
        new_version = previous.version + 1 if previous else 1
        prev_id = previous.id if previous else None

        # Try to extract metadata if it's a CSV
        row_count, col_count, dq_score = None, None, None
        if file.filename.endswith('.csv') and file_size < 100 * 1024 * 1024: # Only auto-parse if < 100MB
            try:
                df = pd.read_csv(file_path)
                row_count = len(df)
                col_count = len(df.columns)
                # Simple DQ score: % of non-null cells
                total_cells = row_count * col_count
                null_cells = df.isnull().sum().sum()
                dq_score = int(((total_cells - null_cells) / total_cells) * 100) if total_cells > 0 else 0
                
                # Load into global memory
                from app.main import get_loaded_datasets
                dfs = get_loaded_datasets()
                dfs[file.filename] = df
            except Exception as e:
                print(f"Failed to parse CSV for metadata: {e}")

        new_dataset = Dataset(
            name=safe_filename,
            original_filename=file.filename,
            file_path=file_path,
            file_size_bytes=file_size,
            file_hash=file_hash,
            file_type=file.filename.split('.')[-1],
            row_count=row_count,
            column_count=col_count,
            data_quality_score=dq_score,
            status="READY",
            version=new_version,
            previous_version_id=prev_id
        )
        db.add(new_dataset)
        db.commit()
        db.refresh(new_dataset)
        
        # Log this admin/governance action
        AuditService.log_event(
            db=db,
            event_type="data_modify",
            action="Dataset Uploaded",
            resource_type="dataset",
            resource_id=str(new_dataset.id),
            resource_name=file.filename,
            event_details={"version": new_version, "size": file_size, "hash": file_hash}
        )

        return {"message": "File uploaded successfully", "dataset_id": new_dataset.id, "version": new_version}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process dataset: {str(e)}")

@router.get("/api/datasets")
async def list_datasets(db: Session = Depends(get_db)):
    datasets = db.query(Dataset).order_by(Dataset.created_at.desc()).all()
    result = []
    for d in datasets:
        result.append({
            "id": d.id,
            "name": d.name,
            "original_filename": d.original_filename,
            "file_size_bytes": d.file_size_bytes,
            "row_count": d.row_count,
            "column_count": d.column_count,
            "data_quality_score": d.data_quality_score,
            "status": d.status,
            "version": d.version,
            "file_hash": d.file_hash,
            "created_at": d.created_at.isoformat() if d.created_at else None
        })
    return {"datasets": result}

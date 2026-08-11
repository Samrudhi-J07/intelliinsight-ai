import uuid
from typing import List
from sqlalchemy.orm import Session
from app.crud.base import CRUDBase
from app.models.dataset import Dataset
from pydantic import BaseModel
from typing import Optional

class DatasetCreate(BaseModel):
    name: str
    description: Optional[str] = None
    file_path: str
    file_type: str
    table_name: Optional[str] = None
    uploaded_by_id: uuid.UUID

class DatasetUpdate(BaseModel):
    name: Optional[str]
    description: Optional[str]
    is_active: Optional[bool]
    row_count: Optional[int]
    column_count: Optional[int]
    data_quality_score: Optional[float]

class CRUDDataset(CRUDBase[Dataset, DatasetCreate, DatasetUpdate]):
    def get_by_user(self, db: Session, *, user_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[Dataset]:
        return db.query(Dataset).filter(Dataset.uploaded_by_id == user_id).offset(skip).limit(limit).all()

dataset = CRUDDataset(Dataset)

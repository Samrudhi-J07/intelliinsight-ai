from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
import json
import os
from datetime import datetime

router = APIRouter(prefix="/api/annotations", tags=["Annotations"])

ANNOTATIONS_FILE = "data/annotations.json"

class AnnotationTag(BaseModel):
    name: str
    color: str

class AnnotationComment(BaseModel):
    user: str
    text: str
    time: str

class AnnotationNote(BaseModel):
    text: str
    time: str

class ColumnAnnotationState(BaseModel):
    description: str = ""
    business_meaning: str = ""
    tags: List[AnnotationTag] = []
    comments: List[AnnotationComment] = []
    notes: List[AnnotationNote] = []

def load_annotations() -> Dict[str, Dict[str, Any]]:
    if os.path.exists(ANNOTATIONS_FILE):
        try:
            with open(ANNOTATIONS_FILE, 'r') as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_annotations(data: Dict[str, Dict[str, Any]]):
    os.makedirs(os.path.dirname(ANNOTATIONS_FILE), exist_ok=True)
    with open(ANNOTATIONS_FILE, 'w') as f:
        json.dump(data, f, indent=4)

@router.get("/{dataset_name}/{column_name}", response_model=ColumnAnnotationState)
def get_column_annotations(dataset_name: str, column_name: str):
    data = load_annotations()
    dataset_data = data.get(dataset_name, {})
    col_data = dataset_data.get(column_name, {})
    return ColumnAnnotationState(**col_data)

@router.post("/{dataset_name}/{column_name}")
def save_column_annotations(dataset_name: str, column_name: str, state: ColumnAnnotationState):
    data = load_annotations()
    if dataset_name not in data:
        data[dataset_name] = {}
    
    data[dataset_name][column_name] = state.dict()
    save_annotations(data)
    return {"status": "success", "message": "Annotations saved successfully"}

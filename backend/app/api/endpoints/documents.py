from fastapi import APIRouter, UploadFile, File, HTTPException, Query
import os
import shutil
import uuid

from app.services.rag.vector_store import VectorStore
from app.services.rag.document_processor import process_pdf

router = APIRouter()
vector_store = VectorStore()

TEMP_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "data", "temp_uploads")
os.makedirs(TEMP_DIR, exist_ok=True)

@router.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
        
    file_path = os.path.join(TEMP_DIR, f"{uuid.uuid4()}_{file.filename}")
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        chunks = process_pdf(file_path)
        
        if not chunks:
            raise HTTPException(status_code=400, detail="No text could be extracted from the PDF.")
            
        metadatas = [{"source": file.filename, "chunk_index": i} for i in range(len(chunks))]
        vector_store.add_documents(chunks, metadatas)
        
        return {"message": "Document processed and added to vector store successfully", "chunks_added": len(chunks)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)

@router.get("/api/documents/search")
async def search_documents(query: str = Query(..., min_length=1), k: int = Query(3, ge=1, le=20)):
    try:
        results = vector_store.search(query, k)
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

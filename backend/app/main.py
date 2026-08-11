import os
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional

# Import Services
from app.services.data_processor import DataProcessor
from app.services.eda import ExploratoryDataAnalysis
from app.services.insight_generator import InsightGenerator
from app.services.chat_manager import ChatManager
from app.services.agents.orchestrator import MultiAgentOrchestrator

# Import Routers
from app.api.endpoints import forecasting
from app.api.endpoints import recommendations
from app.api.endpoints import anomalies
from app.api.endpoints import simulation
from app.api.endpoints import health
from app.api.endpoints import datasets
from app.api.endpoints import reports
from app.api.endpoints import twin
from app.api.endpoints import audit
from app.api.endpoints import compliance
from app.api.endpoints import notifications
from app.api.endpoints import settings
from app.api.endpoints import usage
from app.api import auth
from app.db.database import engine, Base, SessionLocal
from app.db.models import User, Role
from app.core.security import get_password_hash

# --- Initialize Database ---
Base.metadata.create_all(bind=engine)

def seed_db():
    db = SessionLocal()
    if not db.query(Role).first():
        admin_role = Role(name="Admin", description="Full Access")
        db.add(admin_role)
        db.commit()
        db.refresh(admin_role)
        
        admin_user = User(
            email="admin@enterprise.com",
            full_name="Admin User",
            hashed_password=get_password_hash("admin"),
            role_id=admin_role.id
        )
        db.add(admin_user)
        db.commit()
    db.close()

seed_db()

# --- FastAPI App Initialization ---
app = FastAPI(
    title="IntelliInsight AI API (Enterprise Edition)",
    description="Backend API for the IntelliInsight AI Data Platform with PostgreSQL/SQLite and JWT Auth",
    version="2.0.0"
)

from starlette.requests import Request
import time
from app.services.audit_service import AuditService

# --- CORS Configuration ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Audit Logging Middleware ---
@app.middleware("http")
async def audit_log_middleware(request: Request, call_next):
    start_time = time.time()
    try:
        response = await call_next(request)
    except Exception as e:
        import traceback
        print("EXCEPTION IN ENDPOINT:", e)
        traceback.print_exc()
        raise e
    
    process_time = time.time() - start_time
    
    # We can skip logging OPTIONS requests or static health checks if we want to reduce noise
    if request.method != "OPTIONS" and "/api/health" not in request.url.path:
        db = SessionLocal()
        try:
            # Extract basic info
            client_ip = request.client.host if request.client else "unknown"
            user_agent = request.headers.get("user-agent", "unknown")
            
            # Note: At the middleware level, we don't have the fully authenticated user yet
            # unless we decode the JWT token manually here. For now we log anonymous access, 
            # and specific authenticated endpoints can use AuditService.log_event directly 
            # for more detailed logs containing user_id and email.
            
            AuditService.log_event(
                db=db,
                event_type="api_access",
                action=f"HTTP {request.method} {request.url.path}",
                ip_address=client_ip,
                user_agent=user_agent,
                resource_type="endpoint",
                resource_name=request.url.path,
                event_details={"method": request.method, "url": str(request.url)},
                status="success" if response.status_code < 400 else "failure",
                error_message=f"HTTP {response.status_code}" if response.status_code >= 400 else None,
                duration_ms=int(process_time * 1000)
            )
        finally:
            db.close()
            
    return response

# Core Features
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(forecasting.router)
app.include_router(recommendations.router)
app.include_router(anomalies.router)
app.include_router(simulation.router)
app.include_router(health.router)

# Enterprise Infrastructure
from app.api.endpoints import datasets, reports, twin, audit, documents, annotations, profiling
app.include_router(datasets.router)
app.include_router(reports.router)
app.include_router(twin.router)
app.include_router(audit.router)
app.include_router(documents.router)
app.include_router(compliance.router)
app.include_router(notifications.router)
app.include_router(settings.router)
app.include_router(usage.router)
app.include_router(annotations.router)
app.include_router(profiling.router)

# --- Global State (For prototyping without DB) ---
loaded_datasets: Dict[str, pd.DataFrame] = {}

# Background Ambient Monitoring
from app.services.ambient_intelligence import AmbientMonitor
import asyncio

ambient_monitor = AmbientMonitor()

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(ambient_monitor.start())

@app.on_event("shutdown")
async def shutdown_event():
    ambient_monitor.stop()

chat_manager = None
insight_generator = None

def get_loaded_datasets() -> Dict[str, pd.DataFrame]:
    """Load real datasets from DB, fallback to mock data if empty."""
    global loaded_datasets
    if not loaded_datasets:
        # 1. Load real datasets from database/disk
        from app.db.database import SessionLocal
        from app.db.models import Dataset
        import os
        
        db = SessionLocal()
        try:
            db_datasets = db.query(Dataset).all()
            for d in db_datasets:
                if d.file_path and os.path.exists(d.file_path):
                    # Prevent memory crashes and hanging: skip auto-loading files > 15MB
                    file_size = os.path.getsize(d.file_path)
                    if file_size > 15 * 1024 * 1024:
                        print(f"Skipping auto-load for {d.original_filename} (Size: {file_size/(1024*1024):.1f}MB > 15MB)")
                        continue
                        
                    try:
                        df = pd.read_csv(d.file_path)
                        # Fill NaNs so frontend/agents don't crash
                        df = df.fillna("")
                        loaded_datasets[d.original_filename or d.name] = df
                    except Exception as e:
                        print(f"Error loading {d.original_filename}: {e}")
        except Exception as e:
            print(f"DB Error loading datasets: {e}")
        finally:
            db.close()
            
        # 2. Add mock data if needed
        if "mock_enterprise_data.csv" not in loaded_datasets:
            np.random.seed(42)
            dates = pd.date_range('2023-01-01', '2024-12-31', freq='D')
            
            # Financial & Core
            sales = np.random.normal(5000, 1500, len(dates)) + np.linspace(0, 3000, len(dates))
            profit_margin = np.random.uniform(0.1, 0.4, len(dates))
            
            # Customer Health
            csat = np.random.normal(85, 5, len(dates)).clip(0, 100)
            nps = np.random.normal(40, 10, len(dates)).clip(-100, 100)
            churn_rate = np.random.uniform(0.01, 0.05, len(dates))
            
            # Operational Health
            delivery_time = np.random.normal(3, 1, len(dates)).clip(1, 10)
            quality_score = np.random.normal(95, 2, len(dates)).clip(0, 100)
            inventory_turnover = np.random.uniform(4, 12, len(dates))
            
            # Employee Health
            employee_sat = np.random.normal(80, 8, len(dates)).clip(0, 100)
            turnover_rate = np.random.uniform(0.05, 0.15, len(dates))
            
            # Innovation Health
            rnd_investment = sales * np.random.uniform(0.05, 0.15, len(dates))
            digital_adoption = np.random.normal(70, 15, len(dates)).clip(0, 100)

            df = pd.DataFrame({
                'date': dates,
                'product': np.random.choice(['Laptop', 'Phone', 'Tablet', 'Monitor', 'Keyboard'], len(dates)),
                'category': np.random.choice(['Electronics', 'Accessories', 'Gaming'], len(dates)),
                'region': np.random.choice(['North', 'South', 'East', 'West'], len(dates)),
                'customer': np.random.choice(['Business', 'Consumer', 'Enterprise'], len(dates)),
                
                # Expanded Metrics
                'sales': sales,
                'profit': sales * profit_margin,
                'profit_margin': profit_margin,
                'csat_score': csat,
                'nps_score': nps,
                'churn_rate': churn_rate,
                'delivery_days': delivery_time,
                'quality_score': quality_score,
                'inventory_turnover': inventory_turnover,
                'employee_satisfaction': employee_sat,
                'employee_turnover': turnover_rate,
                'rnd_spend': rnd_investment,
                'digital_adoption_rate': digital_adoption
            })
            loaded_datasets['mock_enterprise_data.csv'] = df
            
            loaded_datasets['sales.csv'] = pd.DataFrame({
                "date": dates,
                "revenue": np.random.normal(5000, 1000, len(dates)),
                "cost": np.random.normal(3000, 500, len(dates)),
                "category": np.random.choice(['Electronics', 'Clothing', 'Food'], len(dates))
            })
            
    return loaded_datasets

def get_chat_manager() -> ChatManager:
    global chat_manager
    if chat_manager is None:
        chat_manager = ChatManager(list(get_loaded_datasets().values())[0]) # Legacy support if needed
    return chat_manager

def get_insight_generator() -> InsightGenerator:
    global insight_generator
    if insight_generator is None:
        insight_generator = InsightGenerator(list(get_loaded_datasets().values())[0]) # Legacy support if needed
    return insight_generator

# --- Pydantic Models ---
class ChatRequest(BaseModel):
    query: str

class ChatResponse(BaseModel):
    response: str
    status: str
    context: Optional[Dict[str, Any]] = None
    sql: Optional[str] = None
    chart_json: Optional[Dict[str, Any]] = None
    agent_thoughts: Optional[List[Dict[str, Any]]] = None
    selected_datasets: Optional[List[str]] = None

# --- API Endpoints ---
@app.get("/")
def read_root():
    return {"status": "IntelliInsight AI API is running"}

@app.get("/api/health")
def health_check():
    dfs = get_loaded_datasets()
    return {
        "status": "healthy",
        "datasets_loaded": len(dfs),
        "total_rows": sum(len(df) for df in dfs.values())
    }

@app.post("/api/chat", response_model=ChatResponse)
def chat_with_data(request: ChatRequest):
    try:
        orchestrator = MultiAgentOrchestrator(get_loaded_datasets())
        result = orchestrator.process_query(request.query)
        return ChatResponse(
            response=result.get("response", ""),
            status=result.get("status", "error"),
            context=result.get("context"),
            sql=result.get("sql"),
            chart_json=result.get("chart_json"),
            agent_thoughts=result.get("agent_thoughts"),
            selected_datasets=result.get("selected_datasets")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat/clear")
def clear_chat():
    manager = get_chat_manager()
    manager.clear_conversation()
    return {"status": "success", "message": "Memory cleared."}

@app.get("/api/datasets/available")
def get_available_datasets():
    dfs = get_loaded_datasets()
    return list(dfs.keys())

@app.get("/api/data/preview")
def preview_data(rows: int = 10, dataset_name: Optional[str] = None):
    dfs = get_loaded_datasets()
    if not dfs:
        return []
    
    if dataset_name and dataset_name in dfs and dataset_name != "current_dataset":
        df_preview = dfs[dataset_name].head(rows).fillna("")
    else:
        # Preview the most recently uploaded dataset
        last_key = list(dfs.keys())[-1]
        df_preview = dfs[last_key].head(rows).fillna("")
        
    return df_preview.to_dict(orient="records")

class UploadDataRequest(BaseModel):
    data: List[Dict[str, Any]]
    filename: Optional[str] = "uploaded_data.csv"

@app.post("/api/data/upload")
def upload_data(request: UploadDataRequest):
    global loaded_datasets, chat_manager, insight_generator
    try:
        df = pd.DataFrame(request.data)
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
        
        filename = request.filename if request.filename else f"uploaded_data_{len(loaded_datasets)}.csv"
        loaded_datasets[filename] = df
        
        # Reset managers so they pick up the new dataset
        chat_manager = None
        insight_generator = None
        
        return {"status": "success", "message": f"Successfully loaded {len(df)} rows into {filename}.", "columns": list(df.columns)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to process uploaded data: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    import os
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port)


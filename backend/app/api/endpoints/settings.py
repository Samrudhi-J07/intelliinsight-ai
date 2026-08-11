from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, List, Dict
import json
import os

router = APIRouter()

SETTINGS_FILE = "data/settings.json"

class SettingsModel(BaseModel):
    # Profile
    name: str = "Admin User"
    email: str = "admin@enterprise.com"
    profile_photo: Optional[str] = None
    department: str = "Analytics"
    job_title: str = "Senior Data Analyst"
    phone: str = "+1 234 567 890"
    location: str = "New York, USA"
    bio: str = "Data enthusiast with 5+ years of experience in business intelligence and AI."
    
    # Notifications
    email_alerts: bool = True
    push_alerts: bool = True
    in_app_alerts: bool = True
    report_completed: bool = True
    anomaly_detected: bool = True
    ai_insights: bool = True
    notification_frequency: str = "Real-time"
    
    # Security
    two_factor: bool = True
    session_management: bool = True
    api_key_rotation: bool = False
    
    # Appearance
    theme: str = "dark"
    primary_color: str = "#1a237e"
    accent_color: str = "#7c4dff"
    animation_speed: int = 50
    reduced_motion: bool = False
    
    # AI Assistant
    ai_model: str = "Groq-LLaMA 3.3 70B"
    temperature: float = 0.5
    max_tokens: int = 1024
    response_style: str = "Balanced"
    auto_suggest: bool = True
    auto_generate_charts: bool = True
    proactive_insights: bool = False
    
    # Data Preferences
    default_dataset: str = "Sales.csv"
    rows_to_display: int = 50
    date_format: str = "YYYY-MM-DD"
    number_format: str = "1,234.56"
    default_columns: List[str] = []

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r") as f:
                data = json.load(f)
                return data
        except Exception:
            pass
    # Return defaults
    return SettingsModel().dict()

def save_settings(data: dict):
    os.makedirs("data", exist_ok=True)
    with open(SETTINGS_FILE, "w") as f:
        json.dump(data, f)

@router.get("/api/settings/notifications")
async def get_settings():
    return load_settings()

@router.post("/api/settings/notifications")
async def update_settings(settings: SettingsModel):
    data = settings.dict()
    save_settings(data)
    return {"status": "success", "settings": data}

@router.get("/api/settings/api-keys")
async def get_api_keys():
    return {
        "keys": [
            {"name": "Production App", "key": "pk_prod_xxxxxxxx", "created": "2024-08-01", "status": "Active"},
            {"name": "Test App", "key": "pk_test_yyyyyyyy", "created": "2024-07-15", "status": "Active"}
        ]
    }

from fastapi import APIRouter, HTTPException
from typing import List

from app.services.ambient_intelligence import active_alerts

router = APIRouter()

@router.get("/api/notifications")
async def get_notifications():
    """Returns the list of active anomaly alerts."""
    return {"alerts": active_alerts}

@router.post("/api/notifications/dismiss/{alert_id}")
async def dismiss_notification(alert_id: str):
    """Dismisses a specific alert."""
    global active_alerts
    # Find and remove
    original_len = len(active_alerts)
    # Update the global list in place for this basic prototype
    active_alerts[:] = [alert for alert in active_alerts if alert.get("id") != alert_id]
    
    if len(active_alerts) < original_len:
        return {"status": "success", "message": "Alert dismissed"}
    else:
        raise HTTPException(status_code=404, detail="Alert not found")

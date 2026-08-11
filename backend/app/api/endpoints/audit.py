from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from app.db.database import get_db
from app.services.audit_service import AuditService

router = APIRouter()

@router.get("/api/audit/logs")
async def get_audit_logs(
    limit: int = Query(25, ge=1, le=100),
    offset: int = Query(0, ge=0),
    event_type: Optional[str] = None,
    severity: Optional[str] = None,
    user_email: Optional[str] = None,
    db: Session = Depends(get_db)
):
    try:
        logs = AuditService.query_logs(
            db=db,
            limit=limit,
            offset=offset,
            event_type=event_type,
            severity=severity,
            user_email=user_email
        )
        return {"logs": logs}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/api/audit/stats")
async def get_audit_stats(db: Session = Depends(get_db)):
    try:
        # Simplistic stats for now; in production, this would do SQL aggregations
        # Here we just fetch the last 1000 logs and aggregate them in Python for simplicity
        logs = AuditService.query_logs(db=db, limit=1000)
        
        event_counts = {}
        for log in logs:
            event_counts[log.event_type] = event_counts.get(log.event_type, 0) + 1
            
        recent_failures = [
            {"id": l.id, "action": l.action, "error": l.error_message, "time": l.timestamp}
            for l in logs if l.status != "success"
        ][:5]
        
        return {
            "total_logs": len(logs),
            "events_by_type": event_counts,
            "recent_failures": recent_failures
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/api/audit/verify")
async def verify_audit_integrity(db: Session = Depends(get_db)):
    try:
        result = AuditService.verify_integrity(db=db)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

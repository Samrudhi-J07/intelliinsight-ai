import os
import hmac
import hashlib
import json
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.db.models import AuditLogEntry
from typing import Dict, Any, Optional, List

# Secret key for audit log tampering detection
# In production, this MUST be in an environment variable and rotated securely
AUDIT_SECRET_KEY = os.getenv("AUDIT_SECRET_KEY", "super_secret_enterprise_audit_key_123!").encode('utf-8')

class AuditService:
    @staticmethod
    def _generate_signature(log_data: Dict[str, Any]) -> str:
        """Generates an HMAC-SHA256 signature for the log payload."""
        # Convert payload to a canonical JSON string (sorted keys)
        payload = json.dumps(log_data, sort_keys=True, separators=(',', ':'))
        return hmac.new(AUDIT_SECRET_KEY, payload.encode('utf-8'), hashlib.sha256).hexdigest()

    @staticmethod
    def log_event(
        db: Session,
        event_type: str,
        action: str,
        user_id: Optional[int] = None,
        user_email: Optional[str] = None,
        user_role: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        session_id: Optional[str] = None,
        event_severity: str = "info",
        event_details: Optional[Dict[str, Any]] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        resource_name: Optional[str] = None,
        changes_made: Optional[Dict[str, Any]] = None,
        status: str = "success",
        error_message: Optional[str] = None,
        duration_ms: Optional[int] = None
    ) -> Optional[AuditLogEntry]:
        """
        Create and persist a cryptographically signed audit log entry.
        """
        try:
            # Build payload for signature
            payload = {
                "event_type": event_type,
                "action": action,
                "user_id": user_id,
                "user_email": user_email,
                "ip_address": ip_address,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "status": status
            }
            
            signature = AuditService._generate_signature(payload)
            
            log_entry = AuditLogEntry(
                user_id=user_id,
                user_email=user_email,
                user_role=user_role,
                ip_address=ip_address,
                user_agent=user_agent,
                session_id=session_id,
                event_type=event_type,
                event_severity=event_severity,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                resource_name=resource_name,
                event_details=event_details,
                changes_made=changes_made,
                status=status,
                error_message=error_message,
                duration_ms=duration_ms,
                signature=signature
            )
            db.add(log_entry)
            db.commit()
            db.refresh(log_entry)
            return log_entry
        except Exception as e:
            # If audit logging fails, we should print it to console/server logs.
            print(f"CRITICAL: Failed to write to audit log. Error: {str(e)}")
            db.rollback()
            return None

    @staticmethod
    def query_logs(
        db: Session,
        limit: int = 100,
        offset: int = 0,
        event_type: Optional[str] = None,
        user_email: Optional[str] = None,
        severity: Optional[str] = None
    ) -> List[AuditLogEntry]:
        query = db.query(AuditLogEntry)
        if event_type:
            query = query.filter(AuditLogEntry.event_type == event_type)
        if user_email:
            query = query.filter(AuditLogEntry.user_email == user_email)
        if severity:
            query = query.filter(AuditLogEntry.event_severity == severity)
            
        return query.order_by(desc(AuditLogEntry.timestamp)).offset(offset).limit(limit).all()

    @staticmethod
    def verify_integrity(db: Session, limit: int = 1000) -> Dict[str, Any]:
        """Verifies the cryptographic signatures of recent log entries."""
        logs = db.query(AuditLogEntry).order_by(desc(AuditLogEntry.timestamp)).limit(limit).all()
        tampered_ids = []
        for log in logs:
            payload = {
                "event_type": log.event_type,
                "action": log.action,
                "user_id": log.user_id,
                "user_email": log.user_email,
                "ip_address": log.ip_address,
                "resource_type": log.resource_type,
                "resource_id": log.resource_id,
                "status": log.status
            }
            expected_sig = AuditService._generate_signature(payload)
            if log.signature != expected_sig:
                tampered_ids.append(log.id)
                
        return {
            "total_checked": len(logs),
            "tampered_count": len(tampered_ids),
            "tampered_ids": tampered_ids,
            "status": "FAILED" if tampered_ids else "PASSED"
        }

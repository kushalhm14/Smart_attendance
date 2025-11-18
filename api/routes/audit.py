"""
Audit Logs API Routes
View system audit logs
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import logging

from database.connection import get_db
from database.models import AuditLog, User
from api.routes.auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()

class AuditLogResponse(BaseModel):
    id: str
    user_name: str
    action: str
    entity_type: str
    timestamp: str
    
    class Config:
        from_attributes = True

@router.get("", response_model=List[AuditLogResponse])
async def get_audit_logs(
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user)
):
    """Get audit logs"""
    try:
        with get_db() as db:
            logs = db.query(AuditLog).order_by(
                AuditLog.timestamp.desc()
            ).offset((page - 1) * limit).limit(limit).all()
            
            return [
                AuditLogResponse(
                    id=log.id,
                    user_name=log.user.username if log.user else "System",
                    action=log.action,
                    entity_type=log.entity_type,
                    timestamp=log.timestamp.isoformat()
                )
                for log in logs
            ]
    except Exception as e:
        logger.error(f"Error fetching audit logs: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch audit logs")

"""
Sessions API Routes
Manage class sessions
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid
import logging

from database.connection import get_db
from database.models import ClassSession, SessionStatus, User
from api.routes.auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()

class SessionCreate(BaseModel):
    class_name: str
    subject: str
    start_time: datetime
    end_time: datetime
    auto_close: bool = True

class SessionResponse(BaseModel):
    id: str
    class_name: str
    subject: str
    start_time: str
    end_time: str
    status: str
    created_at: str
    
    class Config:
        from_attributes = True

@router.get("", response_model=List[SessionResponse])
async def get_sessions(
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    """Get all sessions"""
    try:
        with get_db() as db:
            query = db.query(ClassSession)
            if status:
                query = query.filter(ClassSession.status == status)
            sessions = query.order_by(ClassSession.start_time.desc()).all()
            
            return [
                SessionResponse(
                    id=s.id,
                    class_name=s.course_code,   # Map course_code to class_name
                    subject=s.course_name,       # Map course_name to subject
                    start_time=s.start_time.isoformat(),
                    end_time=s.end_time.isoformat(),
                    status=s.status.value,
                    created_at=s.created_at.isoformat()
                )
                for s in sessions
            ]
    except Exception as e:
        logger.error(f"Error fetching sessions: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch sessions")

@router.post("", response_model=SessionResponse, status_code=201)
async def create_session(
    session_data: SessionCreate,
    user_id: str = Depends(get_current_user)
):
    """Create new session"""
    try:
        with get_db() as db:
            # Use current time for session_date if not provided
            from datetime import datetime
            session_date = session_data.start_time
            
            session = ClassSession(
                id=str(uuid.uuid4()),
                course_code=session_data.class_name,  # Map class_name to course_code
                course_name=session_data.subject,     # Map subject to course_name
                professor_id=user_id,
                session_date=session_date,
                start_time=session_data.start_time,
                end_time=session_data.end_time,
                status=SessionStatus.SCHEDULED
            )
            db.add(session)
            db.commit()
            
            logger.info(f"Session {session.course_name} created by user {user_id}")
            
            return SessionResponse(
                id=session.id,
                class_name=session.course_code,  # Map back to class_name for frontend
                subject=session.course_name,      # Map back to subject for frontend
                start_time=session.start_time.isoformat(),
                end_time=session.end_time.isoformat(),
                status=session.status.value,
                created_at=session.created_at.isoformat()
            )
    except Exception as e:
        logger.error(f"Error creating session: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to create session")

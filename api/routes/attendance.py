"""
Attendance API Routes
Mark and manage attendance
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List
from datetime import datetime
import uuid
import base64
import cv2
import numpy as np
import logging

from database.connection import get_db
from database.models import AttendanceRecord, AttendanceStatus, Student, FaceEmbedding
from api.routes.auth import get_current_user
from services import generate_embedding

logger = logging.getLogger(__name__)

router = APIRouter()

class AttendanceMarkRequest(BaseModel):
    session_id: str
    image: str  # Base64 encoded image
    device_id: str

class AttendanceMarkResponse(BaseModel):
    status: str
    student: dict | None
    confidence: float
    timestamp: str
    message: str

@router.post("/mark", response_model=AttendanceMarkResponse)
async def mark_attendance(request: AttendanceMarkRequest):
    """Mark attendance using face recognition"""
    try:
        # Decode base64 image
        img_data = base64.b64decode(request.image.split(',')[1] if ',' in request.image else request.image)
        nparr = np.frombuffer(img_data, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Generate embedding from live image
        live_embedding = generate_embedding(frame)
        if live_embedding is None:
            return AttendanceMarkResponse(
                status="low_confidence",
                student=None,
                confidence=0.0,
                timestamp=datetime.utcnow().isoformat(),
                message="No face detected in image"
            )
        
        # Find matching student
        with get_db() as db:
            embeddings = db.query(FaceEmbedding).join(Student).filter(Student.is_active == True).all()
            
            best_match = None
            best_score = 0.0
            
            for emb in embeddings:
                stored_embedding = np.frombuffer(emb.embedding_vector, dtype=np.float32)
                # Cosine similarity
                similarity = np.dot(live_embedding, stored_embedding) / (
                    np.linalg.norm(live_embedding) * np.linalg.norm(stored_embedding)
                )
                if similarity > best_score:
                    best_score = similarity
                    best_match = emb.student
            
            if best_score < 0.6:  # Threshold
                return AttendanceMarkResponse(
                    status="low_confidence",
                    student=None,
                    confidence=best_score,
                    timestamp=datetime.utcnow().isoformat(),
                    message="No matching student found"
                )
            
            # Check if already marked
            existing = db.query(AttendanceRecord).filter(
                AttendanceRecord.session_id == request.session_id,
                AttendanceRecord.student_id == best_match.id
            ).first()
            
            if existing:
                return AttendanceMarkResponse(
                    status="duplicate",
                    student={
                        "id": best_match.id,
                        "name": f"{best_match.first_name} {best_match.last_name}",
                        "roll_number": best_match.roll_number
                    },
                    confidence=best_score,
                    timestamp=existing.timestamp.isoformat(),
                    message="Attendance already marked"
                )
            
            # Mark attendance
            record = AttendanceRecord(
                id=str(uuid.uuid4()),
                session_id=request.session_id,
                student_id=best_match.id,
                status=AttendanceStatus.PRESENT,
                timestamp=datetime.utcnow(),
                confidence_score=best_score,
                verification_method="face_recognition"
            )
            db.add(record)
            db.commit()
            
            logger.info(f"Attendance marked for {best_match.roll_number}")
            
            return AttendanceMarkResponse(
                status="present",
                student={
                    "id": best_match.id,
                    "name": f"{best_match.first_name} {best_match.last_name}",
                    "roll_number": best_match.roll_number,
                    "photo_path": f"/photos/students/{best_match.roll_number}/profile.jpg" if best_match.photo_path else None
                },
                confidence=best_score,
                timestamp=record.timestamp.isoformat(),
                message="Attendance marked successfully"
            )
            
    except Exception as e:
        logger.error(f"Error marking attendance: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to mark attendance")

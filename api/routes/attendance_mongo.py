"""
MongoDB-based Attendance API
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime
from pymongo import MongoClient
import uuid
import base64
import cv2
import numpy as np
import logging

from services import generate_embedding

logger = logging.getLogger(__name__)

# MongoDB connection
client = MongoClient('mongodb://localhost:27017/')
db = client['attendance_system']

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
    """Mark attendance using face recognition with MongoDB"""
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
        
        # Find matching student from MongoDB
        students = list(db.students.find({'is_active': True}))
        
        best_match = None
        best_score = 0.0
        
        for student in students:
            for embedding_data in student.get('embeddings', []):
                stored_embedding = np.array(embedding_data['vector'], dtype=np.float32)
                # Cosine similarity
                similarity = np.dot(live_embedding, stored_embedding) / (
                    np.linalg.norm(live_embedding) * np.linalg.norm(stored_embedding)
                )
                if similarity > best_score:
                    best_score = similarity
                    best_match = student
        
        if best_score < 0.6:  # Threshold
            return AttendanceMarkResponse(
                status="low_confidence",
                student=None,
                confidence=best_score,
                timestamp=datetime.utcnow().isoformat(),
                message="No matching student found"
            )
        
        # Check if already marked
        existing = db.attendance.find_one({
            'session_id': request.session_id,
            'student_id': best_match['_id']
        })
        
        if existing:
            return AttendanceMarkResponse(
                status="duplicate",
                student={
                    "id": best_match['_id'],
                    "name": best_match['name'],
                    "roll_number": best_match['roll_number'],
                    "department": best_match.get('department', ''),
                    "year": best_match.get('year', 0)
                },
                confidence=best_score,
                timestamp=existing['timestamp'].isoformat(),
                message="Attendance already marked"
            )
        
        # Mark attendance
        attendance_id = str(uuid.uuid4())
        attendance_record = {
            '_id': attendance_id,
            'session_id': request.session_id,
            'student_id': best_match['_id'],
            'status': 'present',
            'timestamp': datetime.utcnow(),
            'confidence_score': float(best_score),
            'device_id': request.device_id
        }
        
        db.attendance.insert_one(attendance_record)
        logger.info(f"Attendance marked for {best_match['roll_number']}")
        
        return AttendanceMarkResponse(
            status="present",
            student={
                "id": best_match['_id'],
                "name": best_match['name'],
                "roll_number": best_match['roll_number'],
                "department": best_match.get('department', ''),
                "year": best_match.get('year', 0)
            },
            confidence=best_score,
            timestamp=attendance_record['timestamp'].isoformat(),
            message="Attendance marked successfully"
        )
        
    except Exception as e:
        logger.error(f"Error marking attendance: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to mark attendance")

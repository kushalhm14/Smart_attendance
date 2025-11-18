"""
MongoDB-based Student API for Attendance System
Stores photos directly in MongoDB as base64
"""
from fastapi import APIRouter, HTTPException, Depends, Form, File, UploadFile
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from pymongo import MongoClient
import uuid
import base64
import cv2
import numpy as np
import json
import logging

from api.routes.auth import get_current_user
from services import generate_embedding

logger = logging.getLogger(__name__)

# MongoDB connection
client = MongoClient('mongodb://localhost:27017/')
db = client['attendance_system']

router = APIRouter()

class StudentResponse(BaseModel):
    id: str
    roll_number: str
    name: str
    email: str
    department: str
    year: int
    photo_count: int
    created_at: str

@router.get("", response_model=List[StudentResponse])
async def get_students(
    skip: int = 0,
    limit: int = 100,
    user_id: str = Depends(get_current_user)
):
    """Get all students"""
    try:
        students = list(db.students.find().skip(skip).limit(limit))
        return [
            StudentResponse(
                id=str(s['_id']),
                roll_number=s['roll_number'],
                name=s['name'],
                email=s['email'],
                department=s.get('department', ''),
                year=s.get('year', 0),
                photo_count=len(s.get('photos', [])),
                created_at=s['created_at'].isoformat()
            )
            for s in students
        ]
    except Exception as e:
        logger.error(f"Error fetching students: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch students")

@router.post("", response_model=StudentResponse, status_code=201)
async def create_student(
    metadata: str = Form(...),
    photos: List[UploadFile] = File(...),
    user_id: str = Depends(get_current_user)
):
    """Create new student with photos in MongoDB"""
    try:
        # Parse metadata
        data = json.loads(metadata)
        roll_number = data.get('roll_number')
        full_name = data.get('name')
        email = data.get('email')
        department = data.get('department', '')
        year = data.get('year', 0)
        
        # Check if student exists
        if db.students.find_one({'$or': [{'roll_number': roll_number}, {'email': email}]}):
            raise HTTPException(status_code=400, detail="Student already exists")
        
        # Process photos and generate embeddings
        photo_data = []
        embeddings = []
        
        for i, photo in enumerate(photos):
            # Read photo
            content = await photo.read()
            nparr = np.frombuffer(content, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            # Convert to base64 for storage
            _, buffer = cv2.imencode('.jpg', img)
            photo_base64 = base64.b64encode(buffer).decode('utf-8')
            photo_data.append({
                'data': photo_base64,
                'index': i
            })
            
            # Generate embedding
            embedding_vector = generate_embedding(img)
            if embedding_vector is not None:
                embeddings.append({
                    'vector': embedding_vector.tolist(),
                    'photo_index': i
                })
        
        if not embeddings:
            raise HTTPException(status_code=400, detail="No face detected in photos")
        
        # Create student document
        student_id = str(uuid.uuid4())
        student = {
            '_id': student_id,
            'roll_number': roll_number,
            'name': full_name,
            'email': email,
            'department': department,
            'year': year,
            'photos': photo_data,
            'embeddings': embeddings,
            'is_active': True,
            'created_by': user_id,
            'created_at': datetime.utcnow()
        }
        
        db.students.insert_one(student)
        logger.info(f"Student {roll_number} created successfully")
        
        return StudentResponse(
            id=student_id,
            roll_number=roll_number,
            name=full_name,
            email=email,
            department=department,
            year=year,
            photo_count=len(photo_data),
            created_at=student['created_at'].isoformat()
        )
        
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid metadata JSON")
    except Exception as e:
        logger.error(f"Error creating student: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{student_id}", response_model=StudentResponse)
async def get_student(
    student_id: str,
    user_id: str = Depends(get_current_user)
):
    """Get student by ID"""
    student = db.students.find_one({'_id': student_id})
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    return StudentResponse(
        id=str(student['_id']),
        roll_number=student['roll_number'],
        name=student['name'],
        email=student['email'],
        department=student.get('department', ''),
        year=student.get('year', 0),
        photo_count=len(student.get('photos', [])),
        created_at=student['created_at'].isoformat()
    )

@router.delete("/{student_id}")
async def delete_student(
    student_id: str,
    user_id: str = Depends(get_current_user)
):
    """Delete student"""
    result = db.students.delete_one({'_id': student_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Student not found")
    
    return {"message": "Student deleted successfully"}

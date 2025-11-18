"""
Students API Routes
CRUD operations for students
"""
from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Form, Query
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from pathlib import Path
import uuid
import cv2
import numpy as np
import logging

from database.connection import get_db
from database.models import Student, FaceEmbedding, User
from api.routes.auth import get_current_user
from services import generate_embedding
from sqlalchemy import or_

logger = logging.getLogger(__name__)

router = APIRouter()

# Pydantic models
class StudentBase(BaseModel):
    roll_number: str
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    department: str
    year: int

class StudentResponse(BaseModel):
    id: str
    roll_number: str
    name: str
    email: str
    department: str
    year: int
    photo_path: Optional[str] = None
    created_at: str
    
    class Config:
        from_attributes = True

class StudentListResponse(BaseModel):
    students: List[StudentResponse]
    total: int

@router.get("", response_model=StudentListResponse)
async def get_students(
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
    department: Optional[str] = None,
    year: Optional[int] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    """Get all students with pagination and filters"""
    try:
        with get_db() as db:
            query = db.query(Student).filter(Student.is_active == True)
            
            # Apply filters
            if department:
                query = query.filter(Student.department == department)
            if year:
                query = query.filter(Student.year == year)
            if search:
                query = query.filter(
                    or_(
                        Student.first_name.ilike(f"%{search}%"),
                        Student.last_name.ilike(f"%{search}%"),
                        Student.roll_number.ilike(f"%{search}%"),
                        Student.email.ilike(f"%{search}%")
                    )
                )
            
            total = query.count()
            students = query.offset((page - 1) * limit).limit(limit).all()
            
            return StudentListResponse(
                students=[
                    StudentResponse(
                        id=s.id,
                        roll_number=s.roll_number,
                        name=f"{s.first_name} {s.last_name}",
                        email=s.email,
                        department=s.department,
                        year=s.year,
                        photo_path=f"/photos/students/{s.roll_number}/profile.jpg" if s.photo_path else None,
                        created_at=s.created_at.isoformat()
                    )
                    for s in students
                ],
                total=total
            )
    except Exception as e:
        logger.error(f"Error fetching students: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch students")

@router.get("/{student_id}", response_model=StudentResponse)
async def get_student(
    student_id: str,
    user_id: str = Depends(get_current_user)
):
    """Get student by ID"""
    try:
        with get_db() as db:
            student = db.query(Student).filter(Student.id == student_id).first()
            if not student:
                raise HTTPException(status_code=404, detail="Student not found")
            
            return StudentResponse(
                id=student.id,
                roll_number=student.roll_number,
                name=f"{student.first_name} {student.last_name}",
                email=student.email,
                department=student.department,
                year=student.year,
                photo_path=f"/photos/students/{student.roll_number}/profile.jpg" if student.photo_path else None,
                created_at=student.created_at.isoformat()
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching student: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to fetch student")

@router.post("", response_model=StudentResponse, status_code=201)
async def create_student(
    metadata: str = Form(...),
    photos: List[UploadFile] = File(...),
    user_id: str = Depends(get_current_user)
):
    """Create new student with photos"""
    import json
    
    try:
        # Parse metadata JSON
        try:
            data = json.loads(metadata)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid metadata JSON")
        
        # Extract fields
        roll_number = data.get("roll_number")
        full_name = data.get("name", "")
        email = data.get("email")
        department = data.get("department")
        year = data.get("year")
        phone = data.get("phone")
        
        # Split name into first and last
        name_parts = full_name.strip().split(maxsplit=1)
        first_name = name_parts[0] if len(name_parts) > 0 else ""
        last_name = name_parts[1] if len(name_parts) > 1 else ""
        
        if not all([roll_number, first_name, email, department, year]):
            raise HTTPException(status_code=400, detail="Missing required fields")
        
        with get_db() as db:
            # Check if student already exists
            existing = db.query(Student).filter(
                or_(
                    Student.roll_number == roll_number,
                    Student.email == email
                )
            ).first()
            
            if existing:
                raise HTTPException(status_code=400, detail="Student already exists")
            
            # Create student ID
            student_id = str(uuid.uuid4())
            
            # Create photos directory
            photos_dir = Path(f"photos/students/{roll_number}")
            photos_dir.mkdir(parents=True, exist_ok=True)
            
            # Save profile photo (first one)
            profile_photo_path = None
            if len(photos) > 0:
                profile_photo_path = str(photos_dir / "profile.jpg")
                content = await photos[0].read()
                nparr = np.frombuffer(content, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                cv2.imwrite(profile_photo_path, img)
            
            # Create student record
            student = Student(
                id=student_id,
                student_id=roll_number,
                roll_number=roll_number,
                first_name=first_name,
                last_name=last_name,
                email=email,
                phone=phone,
                department=department,
                year=year,
                photo_path=profile_photo_path,
                consent_given=True,
                consent_date=datetime.utcnow(),
                is_active=True,
                created_by=user_id
            )
            
            db.add(student)
            db.flush()
            
            # Save all photos and generate embeddings
            for i, photo in enumerate(photos):
                photo_path = photos_dir / f"photo_{i+1}.jpg"
                content = await photo.read()
                nparr = np.frombuffer(content, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                cv2.imwrite(str(photo_path), img)
                
                # Generate face embedding
                embedding_vector = generate_embedding(img)
                if embedding_vector is not None:
                    embedding = FaceEmbedding(
                        id=str(uuid.uuid4()),
                        student_id=student.id,
                        embedding_vector=embedding_vector.tobytes(),
                        embedding_hash=f"hash_{roll_number}_{i}",
                        quality_score=0.95,
                        image_metadata={
                            "captured_at": datetime.utcnow().isoformat(),
                            "photo_path": str(photo_path)
                        }
                    )
                    db.add(embedding)
            
            db.commit()
            
            logger.info(f"Student {roll_number} created successfully by {current_user.email}")
            
            return StudentResponse(
                id=student.id,
                roll_number=student.roll_number,
                name=f"{student.first_name} {student.last_name}",
                email=student.email,
                department=student.department,
                year=student.year,
                photo_path=f"/photos/students/{student.roll_number}/profile.jpg" if profile_photo_path else None,
                created_at=student.created_at.isoformat()
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating student: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to create student")

@router.delete("/{student_id}")
async def delete_student(
    student_id: str,
    user_id: str = Depends(get_current_user)
):
    """Delete student"""
    try:
        with get_db() as db:
            student = db.query(Student).filter(Student.id == student_id).first()
            if not student:
                raise HTTPException(status_code=404, detail="Student not found")
            
            # Soft delete
            student.is_active = False
            db.commit()
            
            logger.info(f"Student {student.roll_number} deleted by {current_user.email}")
            return {"message": "Student deleted successfully"}
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting student: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to delete student")

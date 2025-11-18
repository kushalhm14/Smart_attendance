"""
SQLAlchemy database models for Smart Attendance System
Includes encryption, auditing, and proper relationships
"""
from sqlalchemy import Column, String, Boolean, DateTime, Float, Integer, Text, ForeignKey, LargeBinary, Enum, UniqueConstraint, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB, INET
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func
from datetime import datetime
import uuid
import enum


Base = declarative_base()


# Enums
class UserRole(str, enum.Enum):
    """User roles for RBAC"""
    ADMIN = "admin"
    PROFESSOR = "professor"
    VIEWER = "viewer"


class AttendanceStatus(str, enum.Enum):
    """Attendance status options"""
    PRESENT = "present"
    LATE = "late"
    ABSENT = "absent"
    DISPUTED = "disputed"


class SessionStatus(str, enum.Enum):
    """Class session status"""
    SCHEDULED = "scheduled"
    ONGOING = "ongoing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class MarkedBy(str, enum.Enum):
    """How attendance was marked"""
    AUTO = "auto"
    MANUAL = "manual"


# Models
class User(Base):
    """User model for authentication and authorization"""
    __tablename__ = "users"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.PROFESSOR)
    department = Column(String(100))
    is_active = Column(Boolean, default=True, nullable=False)
    last_login = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    created_students = relationship("Student", back_populates="creator", foreign_keys="Student.created_by")
    class_sessions = relationship("ClassSession", back_populates="professor")
    audit_logs = relationship("AuditLog", back_populates="user")
    
    def __repr__(self):
        return f"<User(username='{self.username}', role='{self.role}')>"


class Student(Base):
    """Student model with consent management"""
    __tablename__ = "students"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    student_id = Column(String(50), unique=True, nullable=False, index=True)
    roll_number = Column(String(50), unique=True, nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True)
    phone = Column(String(20))
    department = Column(String(100), index=True)
    class_name = Column(String(50), index=True)  # e.g., CS-2023
    enrollment_date = Column(DateTime(timezone=True))
    photo_path = Column(String(500))
    
    # Consent & Privacy
    consent_given = Column(Boolean, default=False, nullable=False)
    consent_date = Column(DateTime(timezone=True))
    consent_version = Column(String(10), default="1.0")
    
    # Model versioning
    embedding_version = Column(String(20), default="v1.0")
    
    # Status
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    
    # Audit fields
    created_by = Column(String(36), ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    creator = relationship("User", back_populates="created_students", foreign_keys=[created_by])
    embeddings = relationship("FaceEmbedding", back_populates="student", cascade="all, delete-orphan")
    attendance_records = relationship("AttendanceRecord", back_populates="student", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('idx_student_department_class', 'department', 'class_name'),
        Index('idx_student_active', 'is_active'),
    )
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def __repr__(self):
        return f"<Student(roll_number='{self.roll_number}', name='{self.full_name}')>"


class FaceEmbedding(Base):
    """Encrypted face embeddings for recognition"""
    __tablename__ = "face_embeddings"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    student_id = Column(String(36), ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Encrypted embedding vector (512-dimensional for ArcFace)
    embedding_vector = Column(LargeBinary, nullable=False)  # Encrypted AES-256
    embedding_hash = Column(String(64), nullable=False)  # SHA256 for deduplication
    
    # Metadata
    model_version = Column(String(50), nullable=False, default="arcface_r100")
    image_quality_score = Column(Float)  # 0.0 to 1.0
    capture_angle = Column(String(20))  # frontal, left, right, up, down
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    student = relationship("Student", back_populates="embeddings")
    
    # Indexes
    __table_args__ = (
        Index('idx_embedding_student', 'student_id'),
        Index('idx_embedding_model_version', 'model_version'),
        UniqueConstraint('student_id', 'embedding_hash', name='uq_student_embedding_hash'),
    )
    
    def __repr__(self):
        return f"<FaceEmbedding(student_id='{self.student_id}', model='{self.model_version}')>"


class ClassSession(Base):
    """Class session/schedule for attendance tracking"""
    __tablename__ = "class_sessions"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    course_code = Column(String(50), nullable=False, index=True)
    course_name = Column(String(200), nullable=False)
    professor_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    department = Column(String(100))
    
    # Schedule
    session_date = Column(DateTime(timezone=True), nullable=False, index=True)
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)
    location = Column(String(200))
    
    # Status
    status = Column(Enum(SessionStatus), default=SessionStatus.SCHEDULED, nullable=False)
    
    # Settings
    late_threshold_minutes = Column(Integer, default=15)
    auto_close_minutes = Column(Integer, default=30)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    professor = relationship("User", back_populates="class_sessions")
    attendance_records = relationship("AttendanceRecord", back_populates="class_session", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index('idx_session_professor_date', 'professor_id', 'session_date'),
        Index('idx_session_course_date', 'course_code', 'session_date'),
    )
    
    def __repr__(self):
        return f"<ClassSession(course='{self.course_code}', date='{self.session_date}')>"


class AttendanceRecord(Base):
    """Attendance records with evidence and liveness verification"""
    __tablename__ = "attendance_records"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    student_id = Column(String(36), ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    class_session_id = Column(String(36), ForeignKey("class_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Attendance data
    marked_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    confidence_score = Column(Float, nullable=False)  # Face recognition confidence
    liveness_score = Column(Float, nullable=False)  # Anti-spoofing score
    liveness_passed = Column(Boolean, nullable=False)
    
    # Evidence
    camera_id = Column(String(100))
    frame_snapshot_path = Column(String(500))  # Path to saved frame
    
    # Status
    status = Column(Enum(AttendanceStatus), default=AttendanceStatus.PRESENT, nullable=False)
    marked_by = Column(Enum(MarkedBy), default=MarkedBy.AUTO, nullable=False)
    
    # Dispute management
    disputed = Column(Boolean, default=False, nullable=False)
    dispute_reason = Column(Text)
    dispute_resolved_by = Column(String(36), ForeignKey("users.id"))
    dispute_resolved_at = Column(DateTime(timezone=True))
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationships
    student = relationship("Student", back_populates="attendance_records")
    class_session = relationship("ClassSession", back_populates="attendance_records")
    
    # Indexes and constraints
    __table_args__ = (
        Index('idx_attendance_student_session', 'student_id', 'class_session_id'),
        Index('idx_attendance_marked_at', 'marked_at'),
        UniqueConstraint('student_id', 'class_session_id', name='uq_student_session_attendance'),
    )
    
    def __repr__(self):
        return f"<AttendanceRecord(student_id='{self.student_id}', status='{self.status}')>"


class AuditLog(Base):
    """Audit log for security and compliance"""
    __tablename__ = "audit_logs"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), index=True)
    
    # Action details
    action = Column(String(100), nullable=False, index=True)  # e.g., 'student_added', 'attendance_marked'
    target_type = Column(String(50))  # e.g., 'student', 'attendance'
    target_id = Column(String(36))
    
    # Request metadata
    ip_address = Column(String(45))  # IPv6 compatible
    user_agent = Column(String(500))
    
    # Details (structured JSON)
    details = Column(Text)  # JSON string for SQLite, can be JSONB for PostgreSQL
    
    # Timestamp
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    
    # Relationships
    user = relationship("User", back_populates="audit_logs")
    
    # Indexes
    __table_args__ = (
        Index('idx_audit_user_action', 'user_id', 'action'),
        Index('idx_audit_timestamp', 'timestamp'),
    )
    
    def __repr__(self):
        return f"<AuditLog(action='{self.action}', timestamp='{self.timestamp}')>"


class SystemConfig(Base):
    """System configuration key-value store"""
    __tablename__ = "system_config"
    
    key = Column(String(100), primary_key=True)
    value = Column(Text, nullable=False)
    description = Column(Text)
    updated_by = Column(String(36), ForeignKey("users.id"))
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<SystemConfig(key='{self.key}')>"


class Camera(Base):
    """Camera devices for multi-camera support"""
    __tablename__ = "cameras"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)
    location = Column(String(200))
    camera_url = Column(String(500))  # RTSP/HTTP stream URL or device index
    is_active = Column(Boolean, default=True, nullable=False)
    last_seen = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<Camera(name='{self.name}', location='{self.location}')>"

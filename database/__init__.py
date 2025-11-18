"""Database package for Smart Attendance System"""
from .models import (
    Base,
    User,
    Student,
    FaceEmbedding,
    ClassSession,
    AttendanceRecord,
    AuditLog,
    SystemConfig,
    Camera,
    UserRole,
    AttendanceStatus,
    SessionStatus,
    MarkedBy,
)

__all__ = [
    'Base',
    'User',
    'Student',
    'FaceEmbedding',
    'ClassSession',
    'AttendanceRecord',
    'AuditLog',
    'SystemConfig',
    'Camera',
    'UserRole',
    'AttendanceStatus',
    'SessionStatus',
    'MarkedBy',
]

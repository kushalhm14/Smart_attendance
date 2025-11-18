"""Services package for Smart Attendance System"""
from .encryption_service import encryption_service, encrypt_embedding, decrypt_embedding, hash_password, verify_password
from .face_recognition_service import face_recognition_service, detect_faces, generate_embedding, compute_similarity, recognize_face
from .liveness_detection_service import liveness_detection_service, check_liveness

__all__ = [
    'encryption_service',
    'encrypt_embedding',
    'decrypt_embedding',
    'hash_password',
    'verify_password',
    'face_recognition_service',
    'detect_faces',
    'generate_embedding',
    'compute_similarity',
    'recognize_face',
    'liveness_detection_service',
    'check_liveness',
]

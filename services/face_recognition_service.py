"""
Face Recognition Service
Handles face detection, embedding generation, and recognition using DeepFace
"""
import numpy as np
import cv2
from typing import Optional, List, Tuple, Dict
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# Try to import DeepFace for production-grade recognition
try:
    from deepface import DeepFace
    DEEPFACE_AVAILABLE = True
    logger.info("DeepFace loaded successfully - using production-grade face recognition")
except ImportError:
    DEEPFACE_AVAILABLE = False
    logger.warning("DeepFace not available - using basic face recognition")


class FaceRecognitionService:
    """Face recognition service using DeepFace or fallback to OpenCV"""
    
    def __init__(self):
        self.detector = None
        self.recognizer = None
        self.initialized = False
        self.use_deepface = DEEPFACE_AVAILABLE
        
    def initialize(self):
        """Initialize face detection and recognition models"""
        try:
            if self.use_deepface:
                # DeepFace will auto-download models on first use
                # Models: VGG-Face, Facenet, OpenFace, DeepFace, DeepID, ArcFace, Dlib
                logger.info("Using DeepFace with Facenet512 model")
                self.initialized = True
                return True
            else:
                # Fallback to OpenCV Haar Cascade
                cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
                self.detector = cv2.CascadeClassifier(cascade_path)
                self.initialized = True
                logger.info("Using OpenCV Haar Cascade (basic mode)")
                return True
                
        except Exception as e:
            logger.error(f"Failed to initialize face recognition: {e}")
            return False
            
    def detect_faces(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Detect faces in an image
        
        Args:
            image: Input image (BGR format)
            
        Returns:
            List of face bounding boxes [(x, y, w, h), ...]
        """
        if not self.initialized:
            self.initialize()
            
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            faces = self.detector.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30),
                flags=cv2.CASCADE_SCALE_IMAGE
            )
            
            return [(int(x), int(y), int(w), int(h)) for x, y, w, h in faces]
            
        except Exception as e:
            logger.error(f"Face detection error: {e}")
            return []
            
    def extract_face(self, image: np.ndarray, bbox: Tuple[int, int, int, int]) -> Optional[np.ndarray]:
        """
        Extract face region from image
        
        Args:
            image: Input image
            bbox: Face bounding box (x, y, w, h)
            
        Returns:
            Cropped face image
        """
        try:
            x, y, w, h = bbox
            # Add padding
            padding = 20
            x1 = max(0, x - padding)
            y1 = max(0, y - padding)
            x2 = min(image.shape[1], x + w + padding)
            y2 = min(image.shape[0], y + h + padding)
            
            face = image[y1:y2, x1:x2]
            return face
            
        except Exception as e:
            logger.error(f"Face extraction error: {e}")
            return None
            
    def generate_embedding(self, image: np.ndarray) -> Optional[np.ndarray]:
        """
        Generate face embedding vector
        
        Args:
            image: Face image (BGR format)
            
        Returns:
            512-dimensional embedding vector
        """
        try:
            if self.use_deepface and DEEPFACE_AVAILABLE:
                # Use DeepFace for high-quality embeddings
                # Facenet512 generates 512D embeddings
                embedding_objs = DeepFace.represent(
                    img_path=image,
                    model_name="Facenet512",
                    enforce_detection=False,
                    detector_backend="opencv"
                )
                
                if embedding_objs and len(embedding_objs) > 0:
                    embedding = np.array(embedding_objs[0]["embedding"], dtype=np.float32)
                    logger.debug(f"Generated DeepFace embedding: shape={embedding.shape}")
                    return embedding
                else:
                    logger.warning("DeepFace: No face detected in image")
                    return None
                    
            else:
                # Fallback: Use histogram-based features (basic mode)
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                resized = cv2.resize(gray, (64, 64))
                hist = cv2.calcHist([resized], [0], None, [256], [0, 256])
                
                # Pad to 512 dimensions
                embedding = np.zeros(512, dtype=np.float32)
                embedding[:256] = hist.flatten()
                
                # Normalize
                norm = np.linalg.norm(embedding)
                if norm > 0:
                    embedding = embedding / norm
                    
                return embedding
                
        except Exception as e:
            logger.error(f"Embedding generation error: {e}", exc_info=True)
            return None
            
    def compute_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Compute cosine similarity between two embeddings
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
            
        Returns:
            Similarity score (0-1, higher is more similar)
        """
        try:
            # Cosine similarity
            dot_product = np.dot(embedding1, embedding2)
            norm1 = np.linalg.norm(embedding1)
            norm2 = np.linalg.norm(embedding2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
                
            similarity = dot_product / (norm1 * norm2)
            # Convert from [-1, 1] to [0, 1]
            similarity = (similarity + 1) / 2
            
            return float(similarity)
            
        except Exception as e:
            logger.error(f"Similarity computation error: {e}")
            return 0.0
            
    def assess_quality(self, image: np.ndarray, bbox: Tuple[int, int, int, int]) -> Dict[str, float]:
        """
        Assess face image quality
        
        Args:
            image: Input image
            bbox: Face bounding box
            
        Returns:
            Quality metrics dictionary
        """
        try:
            x, y, w, h = bbox
            face = image[y:y+h, x:x+w]
            
            # Brightness
            gray = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)
            brightness = np.mean(gray) / 255.0
            
            # Sharpness (Laplacian variance)
            laplacian = cv2.Laplacian(gray, cv2.CV_64F)
            sharpness = laplacian.var() / 1000.0  # Normalize
            sharpness = min(1.0, sharpness)
            
            # Size score
            size_score = min(1.0, (w * h) / (150 * 150))
            
            # Overall quality
            quality = (brightness * 0.3 + sharpness * 0.5 + size_score * 0.2)
            
            return {
                'overall': quality,
                'brightness': brightness,
                'sharpness': sharpness,
                'size_score': size_score
            }
            
        except Exception as e:
            logger.error(f"Quality assessment error: {e}")
            return {'overall': 0.0}
            
    def recognize_face(
        self, 
        image: np.ndarray, 
        known_embeddings: List[Tuple[str, np.ndarray]],
        threshold: float = 0.6
    ) -> Optional[Tuple[str, float]]:
        """
        Recognize face in image against known embeddings
        
        Args:
            image: Input image with face
            known_embeddings: List of (student_id, embedding) tuples
            threshold: Recognition confidence threshold
            
        Returns:
            (student_id, confidence) or None if no match
        """
        try:
            # Detect faces
            faces = self.detect_faces(image)
            if not faces:
                return None
                
            # Use first (largest) face
            bbox = max(faces, key=lambda f: f[2] * f[3])
            
            # Generate embedding
            face_img = self.extract_face(image, bbox)
            if face_img is None:
                return None
                
            query_embedding = self.generate_embedding(face_img)
            if query_embedding is None:
                return None
                
            # Find best match
            best_match = None
            best_score = 0.0
            
            for student_id, known_embedding in known_embeddings:
                similarity = self.compute_similarity(query_embedding, known_embedding)
                if similarity > best_score:
                    best_score = similarity
                    best_match = student_id
                    
            if best_score >= threshold:
                return (best_match, best_score)
                
            return None
            
        except Exception as e:
            logger.error(f"Face recognition error: {e}")
            return None


# Global service instance
face_recognition_service = FaceRecognitionService()


# Convenience functions
def detect_faces(image: np.ndarray) -> List[Tuple[int, int, int, int]]:
    """Detect faces in image"""
    return face_recognition_service.detect_faces(image)


def generate_embedding(image: np.ndarray) -> Optional[np.ndarray]:
    """Generate face embedding"""
    return face_recognition_service.generate_embedding(image)


def compute_similarity(emb1: np.ndarray, emb2: np.ndarray) -> float:
    """Compute similarity between embeddings"""
    return face_recognition_service.compute_similarity(emb1, emb2)


def recognize_face(
    image: np.ndarray,
    known_embeddings: List[Tuple[str, np.ndarray]],
    threshold: float = 0.6
) -> Optional[Tuple[str, float]]:
    """Recognize face in image"""
    return face_recognition_service.recognize_face(image, known_embeddings, threshold)

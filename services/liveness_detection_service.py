"""
Liveness Detection Service
Detects if face is real (not a photo/video)
"""
import numpy as np
import cv2
from typing import Optional, Dict
import logging

logger = logging.getLogger(__name__)


class LivenessDetectionService:
    """Liveness detection service"""
    
    def __init__(self):
        self.initialized = False
        self.frame_history = []
        self.max_history = 10
        
    def initialize(self):
        """Initialize liveness detection"""
        try:
            # TODO: Initialize deep learning model for liveness
            # Options: FaceLivenessNet, Silent-Face-Anti-Spoofing
            self.initialized = True
            logger.info("Liveness detection service initialized")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize liveness detection: {e}")
            return False
            
    def detect_blink(self, eye_region: np.ndarray) -> bool:
        """
        Detect eye blink
        
        Args:
            eye_region: Cropped eye region image
            
        Returns:
            True if blink detected
        """
        try:
            # Simplified blink detection using eye aspect ratio
            # TODO: Implement proper eye landmark detection
            gray = cv2.cvtColor(eye_region, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 40, 255, cv2.THRESH_BINARY)
            
            # Calculate ratio of white pixels
            white_ratio = np.sum(thresh == 255) / thresh.size
            
            # If mostly dark, eye is closed
            return white_ratio < 0.3
            
        except Exception as e:
            logger.error(f"Blink detection error: {e}")
            return False
            
    def analyze_texture(self, face_image: np.ndarray) -> float:
        """
        Analyze face texture to detect print/screen attacks
        
        Args:
            face_image: Face image
            
        Returns:
            Liveness score (0-1)
        """
        try:
            gray = cv2.cvtColor(face_image, cv2.COLOR_BGR2GRAY)
            
            # Local Binary Pattern analysis
            # Real faces have more texture variation than printed photos
            
            # Calculate gradient magnitude
            grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
            grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
            gradient_magnitude = np.sqrt(grad_x**2 + grad_y**2)
            
            # High gradient = more texture = likely real
            texture_score = np.mean(gradient_magnitude) / 100.0
            texture_score = min(1.0, texture_score)
            
            return texture_score
            
        except Exception as e:
            logger.error(f"Texture analysis error: {e}")
            return 0.5
            
    def analyze_motion(self, current_frame: np.ndarray) -> float:
        """
        Analyze motion patterns
        
        Args:
            current_frame: Current frame
            
        Returns:
            Motion score (0-1)
        """
        try:
            # Add to history
            self.frame_history.append(current_frame)
            if len(self.frame_history) > self.max_history:
                self.frame_history.pop(0)
                
            if len(self.frame_history) < 3:
                return 0.5
                
            # Calculate optical flow between frames
            prev_gray = cv2.cvtColor(self.frame_history[-2], cv2.COLOR_BGR2GRAY)
            curr_gray = cv2.cvtColor(current_frame, cv2.COLOR_BGR2GRAY)
            
            flow = cv2.calcOpticalFlowFarneback(
                prev_gray, curr_gray, None,
                0.5, 3, 15, 3, 5, 1.2, 0
            )
            
            # Calculate motion magnitude
            magnitude = np.sqrt(flow[..., 0]**2 + flow[..., 1]**2)
            motion_score = np.mean(magnitude) / 10.0
            motion_score = min(1.0, motion_score)
            
            return motion_score
            
        except Exception as e:
            logger.error(f"Motion analysis error: {e}")
            return 0.5
            
    def analyze_color(self, face_image: np.ndarray) -> float:
        """
        Analyze color distribution (screens have different color properties)
        
        Args:
            face_image: Face image
            
        Returns:
            Color score (0-1)
        """
        try:
            # Convert to HSV
            hsv = cv2.cvtColor(face_image, cv2.COLOR_BGR2HSV)
            
            # Real skin has specific hue/saturation ranges
            # Define skin color range
            lower_skin = np.array([0, 20, 70], dtype=np.uint8)
            upper_skin = np.array([20, 255, 255], dtype=np.uint8)
            
            # Create mask
            skin_mask = cv2.inRange(hsv, lower_skin, upper_skin)
            
            # Calculate skin ratio
            skin_ratio = np.sum(skin_mask > 0) / skin_mask.size
            
            # Real faces should have significant skin pixels
            color_score = min(1.0, skin_ratio * 2)
            
            return color_score
            
        except Exception as e:
            logger.error(f"Color analysis error: {e}")
            return 0.5
            
    def check_liveness(self, face_image: np.ndarray, use_motion: bool = False) -> Dict[str, float]:
        """
        Comprehensive liveness check
        
        Args:
            face_image: Face image
            use_motion: Whether to include motion analysis
            
        Returns:
            Dictionary with liveness scores
        """
        if not self.initialized:
            self.initialize()
            
        try:
            # Analyze different aspects
            texture_score = self.analyze_texture(face_image)
            color_score = self.analyze_color(face_image)
            
            motion_score = 0.5
            if use_motion:
                motion_score = self.analyze_motion(face_image)
            
            # Combined score
            if use_motion:
                overall_score = (
                    texture_score * 0.4 +
                    color_score * 0.3 +
                    motion_score * 0.3
                )
            else:
                overall_score = (
                    texture_score * 0.6 +
                    color_score * 0.4
                )
            
            return {
                'overall': overall_score,
                'texture': texture_score,
                'color': color_score,
                'motion': motion_score,
                'is_live': overall_score >= 0.6
            }
            
        except Exception as e:
            logger.error(f"Liveness check error: {e}")
            return {
                'overall': 0.0,
                'is_live': False
            }
            
    def reset(self):
        """Reset frame history"""
        self.frame_history.clear()


# Global service instance
liveness_detection_service = LivenessDetectionService()


# Convenience function
def check_liveness(face_image: np.ndarray, use_motion: bool = False) -> Dict[str, float]:
    """Check if face is live"""
    return liveness_detection_service.check_liveness(face_image, use_motion)

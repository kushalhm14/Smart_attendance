"""
Encryption service for securing face embeddings and sensitive data
Uses AES-256-GCM for encryption
"""
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import hashlib
import numpy as np
import base64
import os
from typing import Tuple
import logging

from config import settings

logger = logging.getLogger(__name__)


class EncryptionService:
    """Service for encrypting/decrypting face embeddings and sensitive data"""
    
    def __init__(self):
        """Initialize encryption service with keys from settings"""
        self.key = self._derive_key()
        self.aesgcm = AESGCM(self.key)
    
    def _derive_key(self) -> bytes:
        """Derive encryption key from master key using PBKDF2"""
        try:
            # Convert hex string to bytes
            master_key = bytes.fromhex(settings.ENCRYPTION_KEY)
            salt = settings.SALT.encode()
            
            # Derive key using PBKDF2
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,  # 256 bits for AES-256
                salt=salt,
                iterations=100000,
                backend=default_backend()
            )
            return kdf.derive(master_key)
        except Exception as e:
            logger.error(f"Error deriving encryption key: {e}")
            raise ValueError("Invalid encryption key configuration")
    
    def encrypt_embedding(self, embedding: np.ndarray) -> Tuple[bytes, str]:
        """
        Encrypt face embedding vector
        
        Args:
            embedding: numpy array of face embedding (typically 512-d)
        
        Returns:
            Tuple of (encrypted_data, embedding_hash)
        """
        try:
            # Convert numpy array to bytes
            embedding_bytes = embedding.tobytes()
            
            # Generate nonce (12 bytes for GCM)
            nonce = os.urandom(12)
            
            # Encrypt
            ciphertext = self.aesgcm.encrypt(nonce, embedding_bytes, None)
            
            # Combine nonce + ciphertext
            encrypted_data = nonce + ciphertext
            
            # Generate hash for deduplication
            embedding_hash = self._hash_embedding(embedding)
            
            return encrypted_data, embedding_hash
        
        except Exception as e:
            logger.error(f"Error encrypting embedding: {e}")
            raise
    
    def decrypt_embedding(self, encrypted_data: bytes, shape: Tuple[int, ...] = (512,), dtype=np.float32) -> np.ndarray:
        """
        Decrypt face embedding vector
        
        Args:
            encrypted_data: encrypted bytes (nonce + ciphertext)
            shape: shape of original embedding array
            dtype: data type of original embedding
        
        Returns:
            numpy array of decrypted embedding
        """
        try:
            # Extract nonce and ciphertext
            nonce = encrypted_data[:12]
            ciphertext = encrypted_data[12:]
            
            # Decrypt
            embedding_bytes = self.aesgcm.decrypt(nonce, ciphertext, None)
            
            # Convert back to numpy array
            embedding = np.frombuffer(embedding_bytes, dtype=dtype).reshape(shape)
            
            return embedding
        
        except Exception as e:
            logger.error(f"Error decrypting embedding: {e}")
            raise
    
    def _hash_embedding(self, embedding: np.ndarray) -> str:
        """Generate SHA256 hash of embedding for deduplication"""
        embedding_bytes = embedding.tobytes()
        return hashlib.sha256(embedding_bytes).hexdigest()
    
    def encrypt_text(self, text: str) -> str:
        """
        Encrypt text data (e.g., sensitive student information)
        
        Args:
            text: plaintext string
        
        Returns:
            base64-encoded encrypted string
        """
        try:
            nonce = os.urandom(12)
            plaintext_bytes = text.encode('utf-8')
            ciphertext = self.aesgcm.encrypt(nonce, plaintext_bytes, None)
            encrypted_data = nonce + ciphertext
            return base64.b64encode(encrypted_data).decode('utf-8')
        except Exception as e:
            logger.error(f"Error encrypting text: {e}")
            raise
    
    def decrypt_text(self, encrypted_text: str) -> str:
        """
        Decrypt text data
        
        Args:
            encrypted_text: base64-encoded encrypted string
        
        Returns:
            decrypted plaintext string
        """
        try:
            encrypted_data = base64.b64decode(encrypted_text.encode('utf-8'))
            nonce = encrypted_data[:12]
            ciphertext = encrypted_data[12:]
            plaintext_bytes = self.aesgcm.decrypt(nonce, ciphertext, None)
            return plaintext_bytes.decode('utf-8')
        except Exception as e:
            logger.error(f"Error decrypting text: {e}")
            raise
    
    def hash_password(self, password: str) -> str:
        """
        Hash password using bcrypt directly
        
        Args:
            password: plaintext password
        
        Returns:
            hashed password
        """
        import bcrypt
        # Truncate password to 72 bytes if needed (bcrypt limit)
        password_bytes = password.encode('utf-8')[:72]
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verify password against hash using bcrypt directly
        
        Args:
            plain_password: plaintext password to verify
            hashed_password: stored hash
        
        Returns:
            True if password matches, False otherwise
        """
        import bcrypt
        # Truncate password to 72 bytes if needed (bcrypt limit)
        password_bytes = plain_password.encode('utf-8')[:72]
        hashed_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hashed_bytes)


# Global encryption service instance
encryption_service = EncryptionService()


# Convenience functions
def encrypt_embedding(embedding: np.ndarray) -> Tuple[bytes, str]:
    """Encrypt face embedding"""
    return encryption_service.encrypt_embedding(embedding)


def decrypt_embedding(encrypted_data: bytes, shape: Tuple[int, ...] = (512,)) -> np.ndarray:
    """Decrypt face embedding"""
    return encryption_service.decrypt_embedding(encrypted_data, shape)


def hash_password(password: str) -> str:
    """Hash password"""
    return encryption_service.hash_password(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password"""
    return encryption_service.verify_password(plain_password, hashed_password)

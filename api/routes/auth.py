"""
Authentication Routes
Handles login, logout, token refresh
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, timedelta
import jwt
import logging

from database.connection import get_db
from database.models import User, UserRole
from services import verify_password, hash_password
from config import settings

logger = logging.getLogger(__name__)

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# Pydantic models
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class LoginResponse(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    user: dict

class RefreshTokenRequest(BaseModel):
    refresh_token: str

# JWT functions
def create_access_token(data: dict, expires_delta: timedelta = None):
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=30)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")
    return encoded_jwt

def verify_token(token: str = Depends(oauth2_scheme)):
    """Verify JWT token"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        return email
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")

def get_current_user(email: str = Depends(verify_token)):
    """Get current authenticated user - returns user ID to avoid session issues"""
    with get_db() as db:
        user = db.query(User).filter(User.email == email, User.is_active == True).first()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        # Return user ID as string to avoid detached instance errors
        return user.id

@router.post("/login", response_model=LoginResponse)
async def login(credentials: LoginRequest):
    """User login endpoint"""
    try:
        with get_db() as db:
            # Find user by email
            user = db.query(User).filter(
                User.email == credentials.email,
                User.is_active == True
            ).first()
            
            if not user or not verify_password(credentials.password, user.password_hash):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Incorrect email or password"
                )
            
            # Update last login
            user.last_login = datetime.utcnow()
            db.commit()
            
            # Create access token
            access_token = create_access_token(
                data={"sub": user.email, "role": user.role.value},
                expires_delta=timedelta(hours=24)
            )
            
            # Create refresh token
            refresh_token = create_access_token(
                data={"sub": user.email, "type": "refresh"},
                expires_delta=timedelta(days=7)
            )
            
            logger.info(f"User {user.email} logged in successfully")
            
            return LoginResponse(
                access_token=access_token,
                refresh_token=refresh_token,
                user={
                    "id": user.id,
                    "name": user.username,
                    "email": user.email,
                    "role": user.role.value
                }
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Login failed")

@router.post("/logout")
async def logout(user_id: str = Depends(get_current_user)):
    """User logout endpoint"""
    logger.info(f"User {current_user.email} logged out")
    return {"message": "Logged out successfully"}

@router.post("/refresh", response_model=LoginResponse)
async def refresh_token(request: RefreshTokenRequest):
    """Refresh access token"""
    try:
        payload = jwt.decode(request.refresh_token, settings.SECRET_KEY, algorithms=["HS256"])
        email = payload.get("sub")
        token_type = payload.get("type")
        
        if token_type != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type")
        
        with get_db() as db:
            user = db.query(User).filter(User.email == email, User.is_active == True).first()
            if not user:
                raise HTTPException(status_code=401, detail="User not found")
            
            # Create new access token
            access_token = create_access_token(
                data={"sub": user.email, "role": user.role.value},
                expires_delta=timedelta(hours=24)
            )
            
            return LoginResponse(
                access_token=access_token,
                user={
                    "id": user.id,
                    "name": user.username,
                    "email": user.email,
                    "role": user.role.value
                }
            )
            
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Refresh token expired")
    except Exception as e:
        logger.error(f"Token refresh error: {e}", exc_info=True)
        raise HTTPException(status_code=401, detail="Invalid refresh token")

@router.get("/me")
async def get_current_user_info(user_id: str = Depends(get_current_user)):
    """Get current user information"""
    with get_db() as db:
        current_user = db.query(User).filter(User.id == user_id).first()
        if not current_user:
            raise HTTPException(status_code=404, detail="User not found")
        return {
            "id": current_user.id,
            "name": current_user.username,
            "email": current_user.email,
            "role": current_user.role.value,
            "department": current_user.department
        }

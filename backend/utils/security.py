"""
Security utilities for password hashing and verification
"""

import bcrypt
import hashlib
from typing import Optional
import re
import os
from datetime import datetime, timedelta
from jose import JWTError, jwt


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.
    Automatically handles passwords longer than 72 bytes.
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password string
    """
    # bcrypt has a 72-byte limit
    # For longer passwords, pre-hash with SHA256
    password_bytes = password.encode('utf-8')
    if len(password_bytes) > 72:
        # Pre-hash with SHA256 and convert to hex string
        password_bytes = hashlib.sha256(password_bytes).hexdigest().encode('utf-8')
    
    # Generate salt and hash
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password_bytes, salt)
    
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against a hash.
    
    Args:
        plain_password: Plain text password to check
        hashed_password: Hashed password to check against
        
    Returns:
        True if password matches, False otherwise
    """
    try:
        # Apply same transformation as hash_password
        password_bytes = plain_password.encode('utf-8')
        if len(password_bytes) > 72:
            password_bytes = hashlib.sha256(password_bytes).hexdigest().encode('utf-8')
        
        hashed_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    except Exception:
        return False


def get_password_strength(password: str) -> dict:
    """
    Check password strength.
    
    Args:
        password: Password to check
    
    Returns:
        dict with strength info including score and feedback
    """
    strength = {
        "score": 0,
        "feedback": [],
        "is_strong": False
    }
    
    if len(password) >= 8:
        strength["score"] += 1
    else:
        strength["feedback"].append("Password should be at least 8 characters")
    
    if len(password) >= 12:
        strength["score"] += 1
    
    if re.search(r'[A-Z]', password):
        strength["score"] += 1
    else:
        strength["feedback"].append("Add uppercase letters")
    
    if re.search(r'[a-z]', password):
        strength["score"] += 1
    else:
        strength["feedback"].append("Add lowercase letters")
    
    if re.search(r'\d', password):
        strength["score"] += 1
    else:
        strength["feedback"].append("Add numbers")
    
    if re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        strength["score"] += 1
    else:
        strength["feedback"].append("Add special characters")
    
    strength["is_strong"] = strength["score"] >= 4
    
    return strength


# JWT Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """
    Create JWT access token.
    
    Args:
        data: Data to encode in token
        expires_delta: Optional expiration time
        
    Returns:
        Encoded JWT token string
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    return encoded_jwt


def verify_token(token: str) -> Optional[dict]:
    """
    Verify and decode JWT token.
    
    Args:
        token: JWT token to verify
        
    Returns:
        Decoded token data or None if invalid
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None

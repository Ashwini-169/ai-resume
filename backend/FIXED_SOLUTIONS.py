"""
FIXED SOLUTIONS - Permanent Implementation Changes
These are the proper fixes that should be implemented in your codebase.
"""

# ============================================================================
# FIXED #1: Update Gemini Model in Service Files
# ============================================================================
"""
File: backend/services/resume_parser_service.py (and other service files)

BEFORE:
    model = genai.GenerativeModel('gemini-pro')

AFTER:
    model = genai.GenerativeModel('gemini-1.5-flash')

Or better - make it configurable:
"""

# In .env file:
# GEMINI_MODEL=gemini-1.5-flash

# In service file:
import os
import google.generativeai as genai

class AIService:
    def __init__(self):
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        self.model = genai.GenerativeModel(model_name)
    
    def generate(self, prompt: str) -> str:
        """Generate content using configured Gemini model"""
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            raise RuntimeError(f"Gemini generation failed: {e}")


# ============================================================================
# FIXED #2: Create Password Utility Module
# ============================================================================
"""
File: backend/utils/security.py (create this file)
"""

from passlib.context import CryptContext
import hashlib
from typing import Optional

# Configure password hashing context
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__default_rounds=12
)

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
    if len(password.encode('utf-8')) > 72:
        password = hashlib.sha256(password.encode('utf-8')).hexdigest()
    
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against a hash.
    
    Args:
        plain_password: Plain text password to check
        hashed_password: Hashed password to check against
        
    Returns:
        True if password matches, False otherwise
    """
    # Apply same transformation as hash_password
    if len(plain_password.encode('utf-8')) > 72:
        plain_password = hashlib.sha256(plain_password.encode('utf-8')).hexdigest()
    
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        return False


def get_password_strength(password: str) -> dict:
    """
    Check password strength.
    
    Returns:
        dict with strength info
    """
    import re
    
    strength = {
        "score": 0,
        "feedback": [],
        "is_strong": False
    }
    
    if len(password) >= 8:
        strength["score"] += 1
    else:
        strength["feedback"].append("Password should be at least 8 characters")
    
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


# ============================================================================
# FIXED #3: Fix Model Imports - Update Project Structure
# ============================================================================
"""
File: backend/__init__.py (create if doesn't exist)
"""

# This file makes 'backend' a proper Python package
# Add this to ensure proper imports:

import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

__version__ = "1.0.0"
__all__ = ["models", "api", "services", "database"]


"""
File: backend/models/__init__.py (update)
"""

from .user import User
from .resume import MasterResume

__all__ = ["User", "MasterResume"]


"""
Then in any file that needs models:
"""

# Option 1: Import from package root
from models import User, MasterResume

# Option 2: Import specific models
from models.user import User
from models.resume import MasterResume

# Both will work with proper __init__.py files


# ============================================================================
# FIXED #4: Database Initialization Service
# ============================================================================
"""
File: backend/services/database_service.py (create this file)
"""

from sqlalchemy import inspect, text
from database.connection import engine, init_db
import logging

logger = logging.getLogger(__name__)


class DatabaseService:
    """Service for database management operations"""
    
    @staticmethod
    def check_tables_exist() -> bool:
        """Check if database tables exist"""
        try:
            inspector = inspect(engine)
            tables = inspector.get_table_names()
            return len(tables) > 0
        except Exception as e:
            logger.error(f"Failed to check tables: {e}")
            return False
    
    @staticmethod
    def initialize_tables(force: bool = False) -> bool:
        """
        Initialize database tables.
        
        Args:
            force: If True, drop existing tables first
            
        Returns:
            True if successful
        """
        try:
            if force:
                logger.warning("Dropping all tables...")
                from database.connection import Base
                Base.metadata.drop_all(bind=engine)
            
            init_db()
            logger.info("Database tables initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize tables: {e}")
            return False
    
    @staticmethod
    def get_table_info() -> dict:
        """Get information about database tables"""
        try:
            inspector = inspect(engine)
            tables = inspector.get_table_names()
            
            info = {
                "table_count": len(tables),
                "tables": {}
            }
            
            for table_name in tables:
                columns = inspector.get_columns(table_name)
                info["tables"][table_name] = {
                    "columns": [col["name"] for col in columns],
                    "column_count": len(columns)
                }
            
            return info
        except Exception as e:
            logger.error(f"Failed to get table info: {e}")
            return {"error": str(e)}
    
    @staticmethod
    def test_connection() -> bool:
        """Test database connection"""
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False


# Usage in app startup:
from fastapi import FastAPI

app = FastAPI()

@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    db_service = DatabaseService()
    
    # Test connection
    if not db_service.test_connection():
        raise RuntimeError("Database connection failed")
    
    # Initialize tables if needed
    if not db_service.check_tables_exist():
        logger.info("No tables found - initializing database...")
        db_service.initialize_tables()


# ============================================================================
# FIXED #5: Comprehensive LLM Provider Manager
# ============================================================================
"""
File: backend/services/llm_service.py (create this file)
"""

from typing import Optional, Dict, Any, List
from enum import Enum
import os
import logging

logger = logging.getLogger(__name__)


class LLMProvider(str, Enum):
    """Supported LLM providers"""
    GEMINI = "gemini"
    OPENAI = "openai"
    CLAUDE = "claude"


class LLMService:
    """Service for managing multiple LLM providers"""
    
    def __init__(self):
        self.providers: Dict[LLMProvider, Any] = {}
        self._initialize_providers()
    
    def _initialize_providers(self):
        """Initialize all available LLM providers"""
        
        # Initialize Gemini
        try:
            import google.generativeai as genai
            api_key = os.getenv("GEMINI_API_KEY")
            if api_key:
                genai.configure(api_key=api_key)
                model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
                self.providers[LLMProvider.GEMINI] = genai.GenerativeModel(model_name)
                logger.info(f"Gemini initialized with model: {model_name}")
        except Exception as e:
            logger.warning(f"Gemini initialization failed: {e}")
        
        # Initialize OpenAI
        try:
            import openai
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key:
                self.providers[LLMProvider.OPENAI] = openai.OpenAI(api_key=api_key)
                logger.info("OpenAI initialized")
        except Exception as e:
            logger.warning(f"OpenAI initialization failed: {e}")
        
        # Initialize Claude
        try:
            import anthropic
            api_key = os.getenv("CLAUDE_API_KEY")
            if api_key:
                self.providers[LLMProvider.CLAUDE] = anthropic.Anthropic(api_key=api_key)
                logger.info("Claude initialized")
        except Exception as e:
            logger.warning(f"Claude initialization failed: {e}")
    
    def is_available(self, provider: LLMProvider) -> bool:
        """Check if a provider is available"""
        return provider in self.providers
    
    def get_available_providers(self) -> List[LLMProvider]:
        """Get list of available providers"""
        return list(self.providers.keys())
    
    def generate(
        self,
        prompt: str,
        provider: Optional[LLMProvider] = None,
        max_tokens: int = 1024,
        temperature: float = 0.7
    ) -> str:
        """
        Generate text using specified or default provider.
        
        Args:
            prompt: Input prompt
            provider: LLM provider to use (defaults to first available)
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            
        Returns:
            Generated text
            
        Raises:
            ValueError: If no providers available or specified provider unavailable
        """
        if not self.providers:
            raise ValueError("No LLM providers available")
        
        # Use first available if not specified
        if provider is None:
            provider = self.get_available_providers()[0]
        
        if not self.is_available(provider):
            raise ValueError(f"Provider {provider} is not available")
        
        try:
            if provider == LLMProvider.GEMINI:
                response = self.providers[provider].generate_content(
                    prompt,
                    generation_config={
                        "temperature": temperature,
                        "max_output_tokens": max_tokens
                    }
                )
                return response.text
            
            elif provider == LLMProvider.OPENAI:
                response = self.providers[provider].chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=max_tokens,
                    temperature=temperature
                )
                return response.choices[0].message.content
            
            elif provider == LLMProvider.CLAUDE:
                response = self.providers[provider].messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=max_tokens,
                    temperature=temperature,
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.content[0].text
            
        except Exception as e:
            logger.error(f"Generation failed with {provider}: {e}")
            raise RuntimeError(f"LLM generation failed: {e}")


# Usage:
llm_service = LLMService()

# Generate with default provider
result = llm_service.generate("Analyze this resume...")

# Generate with specific provider
result = llm_service.generate("Analyze this resume...", provider=LLMProvider.GEMINI)


# ============================================================================
# FIXED #6: Update requirements.txt with All Dependencies
# ============================================================================
"""
File: backend/requirements.txt (update with tested versions)
"""

UPDATED_REQUIREMENTS = """
# FastAPI and web framework
fastapi==0.121.0
uvicorn[standard]==0.38.0
python-multipart==0.0.20

# Database
sqlalchemy>=2.0.25
psycopg==3.1.15
alembic>=1.12.1

# Authentication and security
python-jose[cryptography]==3.5.0
passlib[bcrypt]==1.7.4
bcrypt==5.0.0
python-decouple==3.8

# File processing
PyPDF2==3.0.1
python-docx==1.2.0

# LLM/AI APIs
google-generativeai>=0.8.0
# openai>=1.3.0  # Optional - uncomment if using OpenAI
# anthropic>=0.7.0  # Optional - uncomment if using Claude

# NLP and text processing (optional - for advanced features)
# spacy==3.7.2
# nltk==3.8.1
# scikit-learn==1.3.2

# HTTP client
httpx==0.28.1
requests==2.32.5

# Data processing (optional)
# pandas==2.1.3
# numpy==1.25.2

# Environment variables
python-dotenv==1.2.1

# Testing
pytest==7.4.3
pytest-asyncio==0.21.1

# Development
black==23.11.0
flake8==6.1.0
# mypy==1.7.1
"""

# Save this to requirements.txt and run:
# pip install -r requirements.txt


print("\n" + "="*80)
print("📋 FIXED SOLUTIONS DOCUMENTED")
print("="*80)
print("""
These permanent fixes should be implemented:

1. ✅ Update Gemini model name in service files
2. ✅ Create utils/security.py for password handling
3. ✅ Fix package structure with proper __init__.py files
4. ✅ Create services/database_service.py for DB management
5. ✅ Create services/llm_service.py for multi-provider LLM
6. ✅ Update requirements.txt with tested versions

Implement these changes for a production-ready system.
""")

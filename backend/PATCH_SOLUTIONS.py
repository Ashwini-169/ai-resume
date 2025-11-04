"""
PATCH SOLUTIONS - Quick Temporary Fixes
These are workarounds that allow the system to function while you work on permanent fixes.
"""

# ============================================================================
# PATCH #1: Fix Gemini API Model Name
# ============================================================================
# Problem: gemini-pro is deprecated, use gemini-1.5-flash instead

# BEFORE (in your services or test files):
# model = genai.GenerativeModel('gemini-pro')

# AFTER:
import google.generativeai as genai
import os

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-2.5-flash')  # Updated model name

# Test it:
try:
    response = model.generate_content("Say 'test successful'")
    print(f"✅ Gemini working: {response.text}")
except Exception as e:
    print(f"❌ Gemini error: {e}")


# ============================================================================
# PATCH #2: Fix Password Hashing (bcrypt 72-byte limit)
# ============================================================================
# Problem: bcrypt has a 72-byte password limit

# BEFORE:
# from passlib.context import CryptContext
# pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
# hashed = pwd_context.hash(very_long_password)  # Fails if > 72 bytes

# AFTER - Add password truncation:
from passlib.context import CryptContext
import hashlib

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password_safe(password: str) -> str:
    """Hash password with automatic truncation for bcrypt"""
    # If password is too long, hash it first to get fixed-length
    if len(password.encode()) > 72:
        # Use SHA256 to pre-hash long passwords
        password = hashlib.sha256(password.encode()).hexdigest()
    return pwd_context.hash(password)

def verify_password_safe(plain_password: str, hashed_password: str) -> bool:
    """Verify password with same truncation logic"""
    if len(plain_password.encode()) > 72:
        plain_password = hashlib.sha256(plain_password.encode()).hexdigest()
    return pwd_context.verify(plain_password, hashed_password)

# Test it:
test_pw = "short_password_123"
hashed = hash_password_safe(test_pw)
is_valid = verify_password_safe(test_pw, hashed)
print(f"✅ Password hashing works: {is_valid}")


# ============================================================================
# PATCH #3: Fix Model Imports with Try-Except
# ============================================================================
# Problem: Relative import errors when running standalone scripts

# BEFORE:
# from models.user import User
# from models.resume import MasterResume

# AFTER - Use graceful fallback:
try:
    # Try absolute import first
    from models.user import User
    from models.resume import MasterResume
    MODELS_AVAILABLE = True
except ImportError:
    try:
        # Try relative import
        from .models.user import User
        from .models.resume import MasterResume
        MODELS_AVAILABLE = True
    except ImportError:
        # Models not available - define minimal stubs
        print("⚠️ Models not available - using stubs")
        MODELS_AVAILABLE = False
        
        class User:
            """Stub User model"""
            pass
        
        class MasterResume:
            """Stub Resume model"""
            pass

# Use it:
if MODELS_AVAILABLE:
    print("✅ Models loaded successfully")
else:
    print("⚠️ Running with stub models")


# ============================================================================
# PATCH #4: Make Database Tables Warning Non-Critical
# ============================================================================
# Problem: Tables not found warning

# Quick check and auto-initialize:
from database.connection import engine, init_db
from sqlalchemy import inspect

def ensure_tables_exist():
    """Check if tables exist, create if missing"""
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    
    if not tables:
        print("⚠️ No tables found - initializing database...")
        try:
            init_db()
            print("✅ Database tables created successfully")
            return True
        except Exception as e:
            print(f"❌ Failed to create tables: {e}")
            return False
    else:
        print(f"✅ Found {len(tables)} existing tables")
        return True

# Call at startup:
ensure_tables_exist()


# ============================================================================
# PATCH #5: Optional LLM Providers with Fallback
# ============================================================================
# Problem: Some LLM APIs not installed

class LLMManager:
    """Manage multiple LLM providers with fallbacks"""
    
    def __init__(self):
        self.providers = {}
        self._initialize_providers()
    
    def _initialize_providers(self):
        """Try to initialize all available LLM providers"""
        
        # Try Gemini
        try:
            import google.generativeai as genai
            genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
            self.providers['gemini'] = genai.GenerativeModel('gemini-1.5-flash')
            print("✅ Gemini initialized")
        except Exception as e:
            print(f"⚠️ Gemini not available: {e}")
        
        # Try OpenAI
        try:
            import openai
            openai_key = os.getenv("OPENAI_API_KEY")
            if openai_key:
                self.providers['openai'] = openai.OpenAI(api_key=openai_key)
                print("✅ OpenAI initialized")
        except Exception as e:
            print(f"⚠️ OpenAI not available: {e}")
        
        # Try Claude
        try:
            import anthropic
            claude_key = os.getenv("CLAUDE_API_KEY")
            if claude_key:
                self.providers['claude'] = anthropic.Anthropic(api_key=claude_key)
                print("✅ Claude initialized")
        except Exception as e:
            print(f"⚠️ Claude not available: {e}")
    
    def generate(self, prompt: str, provider: str = None) -> str:
        """Generate text using available provider"""
        
        # If no provider specified, use first available
        if provider is None:
            if not self.providers:
                return "ERROR: No LLM providers available"
            provider = list(self.providers.keys())[0]
        
        if provider not in self.providers:
            return f"ERROR: Provider {provider} not available"
        
        try:
            if provider == 'gemini':
                response = self.providers['gemini'].generate_content(prompt)
                return response.text
            elif provider == 'openai':
                response = self.providers['openai'].chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.choices[0].message.content
            elif provider == 'claude':
                response = self.providers['claude'].messages.create(
                    model="claude-3-sonnet-20240229",
                    max_tokens=1024,
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.content[0].text
        except Exception as e:
            return f"ERROR: {provider} generation failed: {e}"

# Usage:
llm = LLMManager()
result = llm.generate("Test prompt")
print(f"LLM Response: {result}")


# ============================================================================
# PATCH #6: Environment Variable Validator
# ============================================================================
# Problem: Missing environment variables cause silent failures

class EnvValidator:
    """Validate and report missing environment variables"""
    
    REQUIRED = [
        "DATABASE_URL",
        "SECRET_KEY",
        "ALGORITHM",
        "GEMINI_API_KEY"
    ]
    
    OPTIONAL = [
        "OPENAI_API_KEY",
        "CLAUDE_API_KEY",
        "GITHUB_TOKEN",
        "REDIS_URL"
    ]
    
    @classmethod
    def validate(cls):
        """Check all environment variables"""
        from dotenv import load_dotenv
        load_dotenv()
        
        missing_required = []
        missing_optional = []
        
        print("\n🔍 Environment Variable Check:")
        print("="*60)
        
        for var in cls.REQUIRED:
            value = os.getenv(var)
            if value:
                print(f"  ✅ {var:20} - Set")
            else:
                print(f"  ❌ {var:20} - MISSING (REQUIRED)")
                missing_required.append(var)
        
        for var in cls.OPTIONAL:
            value = os.getenv(var)
            if value:
                print(f"  ✅ {var:20} - Set")
            else:
                print(f"  ⚠️  {var:20} - Not set (optional)")
                missing_optional.append(var)
        
        print("="*60)
        
        if missing_required:
            print(f"\n❌ CRITICAL: Missing required variables: {', '.join(missing_required)}")
            print("   Add these to your .env file")
            return False
        elif missing_optional:
            print(f"\n⚠️  Optional variables not set: {', '.join(missing_optional)}")
            print("   Some features may be limited")
            return True
        else:
            print("\n✅ All environment variables configured!")
            return True

# Run validation:
EnvValidator.validate()


print("\n" + "="*80)
print("📋 PATCH SOLUTIONS LOADED")
print("="*80)
print("""
These patches provide temporary workarounds for:
1. ✅ Gemini API model name update
2. ✅ Password hashing bcrypt limit
3. ✅ Model import error handling
4. ✅ Auto-initialize database tables
5. ✅ Multi-provider LLM fallback
6. ✅ Environment variable validation

Apply these in your code until permanent fixes are implemented.
""")

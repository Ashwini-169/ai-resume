"""
LLM Service for managing multiple AI providers
Provides unified interface for Gemini, OpenAI, and Claude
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
    """Service for managing multiple LLM providers with automatic fallback"""
    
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
                logger.info(f"✅ Gemini initialized with model: {model_name}")
        except Exception as e:
            logger.warning(f"⚠️ Gemini initialization failed: {e}")
        
        # Initialize OpenAI
        try:
            import openai
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key and api_key != "your-openai-api-key":
                self.providers[LLMProvider.OPENAI] = openai.OpenAI(api_key=api_key)
                logger.info("✅ OpenAI initialized")
        except Exception as e:
            logger.warning(f"⚠️ OpenAI initialization failed: {e}")
        
        # Initialize Claude
        try:
            import anthropic
            api_key = os.getenv("CLAUDE_API_KEY")
            if api_key and api_key != "your-claude-api-key":
                self.providers[LLMProvider.CLAUDE] = anthropic.Anthropic(api_key=api_key)
                logger.info("✅ Claude initialized")
        except Exception as e:
            logger.warning(f"⚠️ Claude initialization failed: {e}")
    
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
            raise ValueError("No LLM providers available. Please configure at least one API key.")
        
        # Use first available if not specified
        if provider is None:
            provider = self.get_available_providers()[0]
            logger.info(f"Using default provider: {provider}")
        
        if not self.is_available(provider):
            available = ", ".join([p.value for p in self.get_available_providers()])
            raise ValueError(f"Provider {provider} is not available. Available: {available}")
        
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
                    model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=max_tokens,
                    temperature=temperature
                )
                return response.choices[0].message.content
            
            elif provider == LLMProvider.CLAUDE:
                response = self.providers[provider].messages.create(
                    model=os.getenv("CLAUDE_MODEL", "claude-3-sonnet-20240229"),
                    max_tokens=max_tokens,
                    temperature=temperature,
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.content[0].text
            
        except Exception as e:
            logger.error(f"❌ Generation failed with {provider}: {e}")
            raise RuntimeError(f"LLM generation failed: {e}")
    
    def generate_with_fallback(
        self,
        prompt: str,
        max_tokens: int = 1024,
        temperature: float = 0.7
    ) -> Dict[str, Any]:
        """
        Try to generate with automatic fallback to other providers.
        
        Returns:
            Dict with 'text', 'provider', and 'success' keys
        """
        for provider in self.get_available_providers():
            try:
                text = self.generate(prompt, provider, max_tokens, temperature)
                return {
                    "text": text,
                    "provider": provider.value,
                    "success": True
                }
            except Exception as e:
                logger.warning(f"Provider {provider} failed: {e}")
                continue
        
        return {
            "text": None,
            "provider": None,
            "success": False,
            "error": "All LLM providers failed"
        }


# Global instance
_llm_service = None

def get_llm_service() -> LLMService:
    """Get or create global LLM service instance"""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service

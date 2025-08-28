"""
Configuration management for the LiveKit Voice Agent.

This module handles loading and validating configuration from environment variables.
"""

import os
from typing import Optional, Dict, Any
from dataclasses import dataclass
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


@dataclass
class LiveKitConfig:
    """LiveKit server configuration."""
    url: str
    api_key: str
    api_secret: str
    
    @classmethod
    def from_env(cls) -> 'LiveKitConfig':
        """Create LiveKit config from environment variables."""
        return cls(
            url=os.getenv('LIVEKIT_URL', ''),
            api_key=os.getenv('LIVEKIT_API_KEY', ''),
            api_secret=os.getenv('LIVEKIT_API_SECRET', '')
        )
    
    def is_valid(self) -> bool:
        """Check if all required fields are present."""
        return bool(self.url and self.api_key and self.api_secret)


@dataclass
class AIConfig:
    """AI service configuration."""
    openai_api_key: str
    deepgram_api_key: Optional[str] = None
    cartesia_api_key: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 500
    model: str = "gpt-4o-mini"
    
    @classmethod
    def from_env(cls) -> 'AIConfig':
        """Create AI config from environment variables."""
        return cls(
            openai_api_key=os.getenv('OPENAI_API_KEY', ''),
            deepgram_api_key=os.getenv('DEEPGRAM_API_KEY'),
            cartesia_api_key=os.getenv('CARTESIA_API_KEY'),
            temperature=float(os.getenv('AGENT_TEMPERATURE', '0.7')),
            max_tokens=int(os.getenv('AGENT_MAX_TOKENS', '500')),
            model=os.getenv('OPENAI_MODEL', 'gpt-4o-mini')
        )
    
    def is_valid(self) -> bool:
        """Check if required AI configuration is present."""
        return bool(self.openai_api_key)


@dataclass
class AgentConfig:
    """Agent behavior configuration."""
    name: str = "NativAI Voice Assistant"
    log_level: str = "INFO"
    
    @classmethod
    def from_env(cls) -> 'AgentConfig':
        """Create agent config from environment variables."""
        return cls(
            name=os.getenv('AGENT_NAME', 'NativAI Voice Assistant'),
            log_level=os.getenv('LOG_LEVEL', 'INFO')
        )


class Config:
    """Main configuration class that combines all configuration sections."""
    
    def __init__(self):
        self.livekit = LiveKitConfig.from_env()
        self.ai = AIConfig.from_env()
        self.agent = AgentConfig.from_env()
    
    def validate(self) -> Dict[str, Any]:
        """
        Validate all configuration sections.
        
        Returns:
            Dict with validation results and any error messages.
        """
        validation_result = {
            'valid': True,
            'errors': [],
            'warnings': []
        }
        
        # Validate LiveKit config
        if not self.livekit.is_valid():
            validation_result['valid'] = False
            missing_livekit = []
            if not self.livekit.url:
                missing_livekit.append('LIVEKIT_URL')
            if not self.livekit.api_key:
                missing_livekit.append('LIVEKIT_API_KEY')
            if not self.livekit.api_secret:
                missing_livekit.append('LIVEKIT_API_SECRET')
            validation_result['errors'].append(f"Missing LiveKit configuration: {', '.join(missing_livekit)}")
        
        # Validate AI config
        if not self.ai.is_valid():
            validation_result['valid'] = False
            validation_result['errors'].append("Missing OPENAI_API_KEY")
        
        # Check for optional but recommended configurations
        if not self.ai.deepgram_api_key:
            validation_result['warnings'].append("DEEPGRAM_API_KEY not set - STT may not work optimally")
        
        if not self.ai.cartesia_api_key:
            validation_result['warnings'].append("CARTESIA_API_KEY not set - will use OpenAI TTS as fallback")
        
        return validation_result
    
    def get_env_template(self) -> str:
        """
        Generate a template for environment variables.
        
        Returns:
            String containing environment variable template.
        """
        template = """# LiveKit Configuration
LIVEKIT_URL=wss://your-domain.livekit.cloud
LIVEKIT_API_KEY=your_livekit_api_key_here
LIVEKIT_API_SECRET=your_livekit_api_secret_here

# OpenAI Configuration (Required)
OPENAI_API_KEY=your_openai_api_key_here

# Speech-to-Text Configuration (Recommended)
DEEPGRAM_API_KEY=your_deepgram_api_key_here

# Text-to-Speech Configuration (Optional)
CARTESIA_API_KEY=your_cartesia_api_key_here

# Agent Configuration (Optional)
AGENT_NAME=NativAI Voice Assistant
AGENT_TEMPERATURE=0.7
AGENT_MAX_TOKENS=500
OPENAI_MODEL=gpt-4o-mini

# Logging Configuration (Optional)
LOG_LEVEL=INFO"""
        return template


# Global config instance
config = Config()

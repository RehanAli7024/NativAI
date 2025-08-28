#!/usr/bin/env python3

"""
LiveKit Voice Agent Implementation

This module creates a voice agent using LiveKit infrastructure with support for:
- Speech-to-Text (STT) using Deepgram
- Large Language Model (LLM) using OpenAI
- Text-to-Speech (TTS) using Cartesia
- Voice Activity Detection (VAD) using Silero
- Noise cancellation for improved audio quality
"""

import os
import asyncio
import logging
from typing import Optional
from dotenv import load_dotenv

# LiveKit imports
from livekit import agents, rtc
from livekit.agents import (
    AgentSession, 
    Agent, 
    RoomInputOptions,
    JobContext,
    WorkerOptions
)
from livekit.plugins import (
    openai, 
    deepgram, 
    cartesia, 
    silero, 
    noise_cancellation
)
from livekit.plugins.turn_detector.multilingual import MultilingualModel

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class VoiceAssistant(Agent):
    """
    A voice assistant agent that can engage in natural conversation
    with users through speech-to-speech interaction.
    """
    
    def __init__(self, instructions: Optional[str] = None) -> None:
        """
        Initialize the voice assistant with custom instructions.
        
        Args:
            instructions: Custom instructions for the agent's behavior
        """
        default_instructions = """
        You are a helpful and friendly voice assistant. You should:
        - Respond naturally and conversationally
        - Keep responses concise but informative
        - Ask clarifying questions when needed
        - Be polite and professional
        - Adapt your tone to match the user's communication style
        """
        
        super().__init__(instructions=instructions or default_instructions)
        logger.info("VoiceAssistant initialized")


async def entrypoint(ctx: JobContext):
    """
    Main entry point for the agent. Sets up the agent session with all
    necessary plugins and starts the conversation.
    
    Args:
        ctx: Job context containing room and participant information
    """
    logger.info(f"Starting agent for room: {ctx.room.name}")
    
    try:
        # Verify required environment variables
        required_env_vars = [
            "LIVEKIT_URL",
            "LIVEKIT_API_KEY", 
            "LIVEKIT_API_SECRET",
            "OPENAI_API_KEY"
        ]
        
        missing_vars = [var for var in required_env_vars if not os.getenv(var)]
        if missing_vars:
            logger.error(f"Missing required environment variables: {missing_vars}")
            return
            
        # Initialize plugins with error handling
        stt_plugin = None
        tts_plugin = None
        
        # Speech-to-Text setup
        if os.getenv("DEEPGRAM_API_KEY"):
            stt_plugin = deepgram.STT()
            logger.info("Using Deepgram for STT")
        else:
            logger.warning("DEEPGRAM_API_KEY not found, STT may not work properly")
            
        # Text-to-Speech setup
        if os.getenv("CARTESIA_API_KEY"):
            tts_plugin = cartesia.TTS()
            logger.info("Using Cartesia for TTS")
        else:
            logger.warning("CARTESIA_API_KEY not found, using fallback TTS")
            # Fallback to OpenAI TTS if Cartesia is not available
            tts_plugin = openai.TTS()
            
        # Initialize the agent session with plugins
        session = AgentSession(
            stt=stt_plugin,
            llm=openai.LLM(
                model="gpt-4o-mini",
                temperature=0.7,
                max_tokens=500
            ),
            tts=tts_plugin,
            vad=silero.VAD.load(),
            turn_detection=MultilingualModel(),
        )
        
        logger.info("Agent session initialized successfully")
        
        # Start the session with room input options
        await session.start(
            room=ctx.room,
            agent=VoiceAssistant(),
            room_input_options=RoomInputOptions(
                noise_cancellation=noise_cancellation.BVC(),
            ),
        )
        
        logger.info("Agent session started")
        
        # Wait for participants to join
        await ctx.room.wait_for_participant()
        logger.info("Participant joined, sending greeting")
        
        # Greet the user upon connection
        await session.generate_reply(
            instructions="Greet the user warmly and briefly introduce yourself as their voice assistant. Ask how you can help them today."
        )
        
    except Exception as e:
        logger.error(f"Error in agent entrypoint: {e}")
        raise


def validate_environment():
    """
    Validate that all required environment variables are set.
    
    Returns:
        bool: True if all required variables are set, False otherwise
    """
    required_vars = {
        "LIVEKIT_URL": "LiveKit server URL (e.g., wss://your-domain.livekit.cloud)",
        "LIVEKIT_API_KEY": "LiveKit API key",
        "LIVEKIT_API_SECRET": "LiveKit API secret", 
        "OPENAI_API_KEY": "OpenAI API key for LLM"
    }
    
    optional_vars = {
        "DEEPGRAM_API_KEY": "Deepgram API key for STT (recommended)",
        "CARTESIA_API_KEY": "Cartesia API key for TTS (optional, will use OpenAI TTS as fallback)"
    }
    
    missing_required = []
    missing_optional = []
    
    for var, description in required_vars.items():
        if not os.getenv(var):
            missing_required.append(f"  {var}: {description}")
            
    for var, description in optional_vars.items():
        if not os.getenv(var):
            missing_optional.append(f"  {var}: {description}")
    
    if missing_required:
        print("❌ Missing required environment variables:")
        for var in missing_required:
            print(var)
        print("\nPlease set these variables in your .env file or environment.")
        return False
        
    if missing_optional:
        print("⚠️  Missing optional environment variables:")
        for var in missing_optional:
            print(var)
        print()
        
    print("✅ Environment validation passed!")
    return True


def main():
    """
    Main function to run the LiveKit voice agent.
    """
    print("🎤 LiveKit Voice Agent")
    print("=" * 50)
    
    # Validate environment before starting
    if not validate_environment():
        return
    
    # Configure worker options
    worker_options = WorkerOptions(
        entrypoint_fnc=entrypoint,
        agent_name="NativAI Voice Assistant",
        # Add any additional worker configuration here
    )
    
    print("Starting agent worker...")
    print("Use 'python agent.py dev' to run in development mode")
    print("Use 'python agent.py console' to test in console mode")
    print("Press Ctrl+C to stop")
    
    try:
        # Run the agent
        agents.cli.run_app(worker_options)
    except KeyboardInterrupt:
        print("\n👋 Agent stopped by user")
    except Exception as e:
        logger.error(f"Agent failed to start: {e}")
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()

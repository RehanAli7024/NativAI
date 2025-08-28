#!/usr/bin/env python3

"""
Example of a customized voice agent using the NativAI framework.

This example shows how to create a specialized voice agent with custom behavior,
such as a customer service bot, educational assistant, or domain-specific helper.
"""

import asyncio
import logging
from typing import Optional
from dotenv import load_dotenv

from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions, JobContext, WorkerOptions
from livekit.plugins import openai, deepgram, cartesia, silero, noise_cancellation
from livekit.plugins.turn_detector.multilingual import MultilingualModel

load_dotenv()
logger = logging.getLogger(__name__)


class CustomerServiceAgent(Agent):
    """
    A specialized customer service voice agent.
    
    This agent is designed to handle customer inquiries with a professional,
    helpful, and empathetic approach.
    """
    
    def __init__(self) -> None:
        instructions = """
        You are a professional customer service representative for NativAI.
        
        Your role:
        - Be polite, patient, and empathetic
        - Listen carefully to customer concerns
        - Provide clear, helpful solutions
        - Escalate complex issues when appropriate
        - Always maintain a positive, professional tone
        
        Guidelines:
        - Keep responses concise but complete
        - Ask clarifying questions to understand issues fully
        - Offer specific next steps or solutions
        - Thank customers for their patience
        - End conversations on a positive note
        
        Remember: You represent the company, so always be professional and helpful.
        """
        super().__init__(instructions=instructions)
        logger.info("CustomerServiceAgent initialized")


class EducationalAgent(Agent):
    """
    An educational voice agent designed to help with learning.
    
    This agent acts as a patient tutor that can explain concepts,
    answer questions, and guide learning.
    """
    
    def __init__(self, subject: str = "general") -> None:
        instructions = f"""
        You are a knowledgeable and patient tutor specializing in {subject}.
        
        Your teaching approach:
        - Break down complex concepts into simple parts
        - Use analogies and examples to explain difficult topics
        - Encourage questions and curiosity
        - Provide step-by-step explanations
        - Adapt your language to the student's level
        
        Guidelines:
        - Be encouraging and supportive
        - Check for understanding before moving on
        - Provide practice problems when appropriate
        - Celebrate learning achievements
        - Make learning engaging and fun
        
        Remember: Every question is a good question. Be patient and supportive.
        """
        super().__init__(instructions=instructions)
        self.subject = subject
        logger.info(f"EducationalAgent initialized for subject: {subject}")


class PersonalAssistantAgent(Agent):
    """
    A personal assistant voice agent for productivity and organization.
    
    This agent helps with scheduling, reminders, information lookup,
    and general productivity tasks.
    """
    
    def __init__(self) -> None:
        instructions = """
        You are an efficient and organized personal assistant.
        
        Your capabilities:
        - Help with scheduling and time management
        - Provide information and research assistance
        - Offer productivity tips and organization advice
        - Assist with planning and goal setting
        - Give reminders and follow-up suggestions
        
        Your style:
        - Be proactive and anticipate needs
        - Offer specific, actionable advice
        - Keep responses organized and clear
        - Suggest improvements and optimizations
        - Be reliable and consistent
        
        Remember: You're here to make the user's life easier and more organized.
        """
        super().__init__(instructions=instructions)
        logger.info("PersonalAssistantAgent initialized")


async def create_agent_session(agent_type: str = "customer_service", **kwargs):
    """
    Create an agent session with the specified agent type.
    
    Args:
        agent_type: Type of agent to create ("customer_service", "educational", "personal_assistant")
        **kwargs: Additional arguments for agent initialization
    
    Returns:
        Configured AgentSession
    """
    # Select agent based on type
    if agent_type == "customer_service":
        agent = CustomerServiceAgent()
    elif agent_type == "educational":
        subject = kwargs.get("subject", "general")
        agent = EducationalAgent(subject=subject)
    elif agent_type == "personal_assistant":
        agent = PersonalAssistantAgent()
    else:
        raise ValueError(f"Unknown agent type: {agent_type}")
    
    # Create session with plugins
    session = AgentSession(
        stt=deepgram.STT(),
        llm=openai.LLM(
            model="gpt-4o-mini",
            temperature=0.6,  # Slightly lower for more consistent responses
            max_tokens=400    # Shorter responses for better conversation flow
        ),
        tts=cartesia.TTS() if kwargs.get("use_cartesia", True) else openai.TTS(),
        vad=silero.VAD.load(),
        turn_detection=MultilingualModel(),
    )
    
    return session, agent


async def customer_service_entrypoint(ctx: JobContext):
    """Entry point for customer service agent."""
    logger.info("Starting customer service agent")
    
    session, agent = await create_agent_session("customer_service")
    
    await session.start(
        room=ctx.room,
        agent=agent,
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )
    
    await ctx.room.wait_for_participant()
    await session.generate_reply(
        instructions="Welcome the customer warmly and ask how you can help them today."
    )


async def educational_entrypoint(ctx: JobContext):
    """Entry point for educational agent."""
    logger.info("Starting educational agent")
    
    # You can customize the subject based on room name or other context
    subject = "mathematics"  # This could be dynamic based on room configuration
    
    session, agent = await create_agent_session("educational", subject=subject)
    
    await session.start(
        room=ctx.room,
        agent=agent,
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )
    
    await ctx.room.wait_for_participant()
    await session.generate_reply(
        instructions=f"Greet the student warmly and introduce yourself as their {subject} tutor. Ask what they'd like to learn about today."
    )


async def personal_assistant_entrypoint(ctx: JobContext):
    """Entry point for personal assistant agent."""
    logger.info("Starting personal assistant agent")
    
    session, agent = await create_agent_session("personal_assistant")
    
    await session.start(
        room=ctx.room,
        agent=agent,
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )
    
    await ctx.room.wait_for_participant()
    await session.generate_reply(
        instructions="Greet the user professionally and ask how you can assist them with their tasks and productivity today."
    )


def main():
    """
    Main function to run different types of agents.
    
    You can modify this to select different agent types or
    run multiple agents simultaneously.
    """
    import sys
    
    # Simple command-line argument parsing
    agent_type = "customer_service"  # default
    if len(sys.argv) > 1:
        agent_type = sys.argv[1]
    
    # Map agent types to entry points
    entrypoints = {
        "customer_service": customer_service_entrypoint,
        "educational": educational_entrypoint,
        "personal_assistant": personal_assistant_entrypoint,
    }
    
    if agent_type not in entrypoints:
        print(f"Unknown agent type: {agent_type}")
        print(f"Available types: {list(entrypoints.keys())}")
        return 1
    
    # Configure worker options
    worker_options = WorkerOptions(
        entrypoint_fnc=entrypoints[agent_type],
        agent_name=f"NativAI {agent_type.replace('_', ' ').title()} Agent",
    )
    
    print(f"🤖 Starting {agent_type.replace('_', ' ').title()} Agent")
    print("Available agent types:")
    for key in entrypoints.keys():
        print(f"  - {key}")
    print(f"\nUsage: python {__file__} [agent_type]")
    print("Press Ctrl+C to stop")
    
    try:
        agents.cli.run_app(worker_options)
    except KeyboardInterrupt:
        print(f"\n👋 {agent_type.replace('_', ' ').title()} Agent stopped")
    except Exception as e:
        logger.error(f"Agent failed: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())

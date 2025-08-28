# NativAI Voice Agent 🎤

A sophisticated voice agent built with LiveKit infrastructure that enables natural speech-to-speech conversations using state-of-the-art AI models.

## Features

- 🎯 **Real-time Voice Interaction**: Natural conversation through speech-to-speech
- 🧠 **Advanced AI**: Powered by OpenAI's GPT models for intelligent responses  
- 🎙️ **High-Quality STT**: Speech-to-Text using Deepgram for accurate transcription
- 🔊 **Natural TTS**: Text-to-Speech with Cartesia or OpenAI for human-like voice
- 🔇 **Noise Cancellation**: Built-in audio enhancement for clear communication
- 🌍 **Multilingual Support**: Voice activity detection across multiple languages
- ⚡ **Low Latency**: Optimized for real-time conversation with minimal delays

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   User Voice    │───▶│   LiveKit Room   │───▶│  Voice Agent    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Audio Processing│    │  Speech-to-Text  │    │ Language Model  │
│ & Enhancement   │    │   (Deepgram)     │    │   (OpenAI)      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Voice Activity  │    │ Text-to-Speech   │    │  Agent Response │
│   Detection     │    │   (Cartesia)     │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## Prerequisites

- Python 3.9 or higher
- LiveKit account and credentials
- OpenAI API key
- (Recommended) Deepgram API key for superior STT
- (Optional) Cartesia API key for enhanced TTS

## Quick Start

### 1. Clone and Setup

```bash
# Clone the repository (if applicable) or ensure you have the files
cd NativAI

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the project root:

```bash
# Copy the template and fill in your credentials
cp config.py .env  # Use the template from config.py

# Edit .env with your actual credentials
```

Required environment variables:
```env
# LiveKit Configuration
LIVEKIT_URL=wss://your-domain.livekit.cloud
LIVEKIT_API_KEY=your_livekit_api_key_here
LIVEKIT_API_SECRET=your_livekit_api_secret_here

# OpenAI Configuration (Required)
OPENAI_API_KEY=your_openai_api_key_here

# Speech-to-Text Configuration (Recommended)
DEEPGRAM_API_KEY=your_deepgram_api_key_here

# Text-to-Speech Configuration (Optional)
CARTESIA_API_KEY=your_cartesia_api_key_here
```

### 3. Get Your API Keys

#### LiveKit Credentials
1. Sign up at [LiveKit Cloud](https://cloud.livekit.io/)
2. Create a new project
3. Copy your API Key, Secret, and WebSocket URL

#### OpenAI API Key
1. Visit [OpenAI Platform](https://platform.openai.com/api-keys)
2. Create a new API key
3. Copy the key to your `.env` file

#### Deepgram API Key (Recommended)
1. Sign up at [Deepgram Console](https://console.deepgram.com/)
2. Create a new API key
3. Add it to your `.env` file

#### Cartesia API Key (Optional)
1. Sign up at [Cartesia](https://cartesia.ai/)
2. Generate an API key
3. Add it to your `.env` file

### 4. Run the Agent

```bash
# Download required model files (first time only)
python agent.py download-files

# Test in console mode (text-based testing)
python agent.py console

# Run in development mode (with web interface)
python agent.py dev

# Run in production mode
python agent.py start
```

## Usage Modes

### Console Mode
Test your agent with text-based interaction:
```bash
python agent.py console
```

### Development Mode
Run with a web interface for testing:
```bash
python agent.py dev
```
Then open your browser to the displayed URL (typically `http://localhost:3000`)

### Production Mode
Deploy the agent to handle real connections:
```bash
python agent.py start
```

## Configuration Options

### Agent Behavior
Customize the agent's personality and behavior by modifying the `VoiceAssistant` class in `agent.py`:

```python
class VoiceAssistant(Agent):
    def __init__(self, instructions: Optional[str] = None) -> None:
        custom_instructions = """
        You are a specialized assistant for [your use case].
        - Be helpful and professional
        - Keep responses under 30 seconds
        - Ask clarifying questions when needed
        """
        super().__init__(instructions=custom_instructions)
```

### Model Configuration
Adjust AI model parameters in your `.env` file:
```env
OPENAI_MODEL=gpt-4o-mini
AGENT_TEMPERATURE=0.7
AGENT_MAX_TOKENS=500
```

### Audio Settings
The agent includes automatic:
- Noise cancellation
- Voice activity detection
- Turn detection for natural conversation flow

## Troubleshooting

### Common Issues

**"Missing required environment variables"**
- Ensure all required variables are set in your `.env` file
- Check that the `.env` file is in the project root directory

**"Agent failed to connect to LiveKit"**
- Verify your LiveKit URL, API key, and secret
- Check that your LiveKit project is active
- Ensure your network allows WebSocket connections

**"STT not working properly"**
- Verify your Deepgram API key is correct
- Check your Deepgram account has sufficient credits
- Ensure your microphone permissions are granted

**"Poor audio quality"**
- Check your microphone and speaker setup
- Verify network connection stability
- Consider using headphones to prevent echo

### Debug Mode
Enable detailed logging:
```env
LOG_LEVEL=DEBUG
```

Then run with verbose output:
```bash
python agent.py dev --verbose
```

## Development

### Project Structure
```
NativAI/
├── agent.py           # Main agent implementation
├── config.py          # Configuration management
├── requirements.txt   # Python dependencies
├── README.md         # This file
└── .env              # Environment variables (create this)
```

### Extending the Agent

1. **Custom Instructions**: Modify the `VoiceAssistant` class
2. **Additional Plugins**: Add new LiveKit plugins in the `entrypoint` function
3. **Custom Logic**: Implement business logic in the agent's conversation flow

### Testing
```bash
# Run basic tests
python -m pytest

# Test specific components
python -c "from config import config; print(config.validate())"
```

## API Reference

### VoiceAssistant Class
```python
class VoiceAssistant(Agent):
    def __init__(self, instructions: Optional[str] = None) -> None:
        # Initialize with custom instructions
```

### Configuration Classes
- `LiveKitConfig`: LiveKit server settings
- `AIConfig`: AI model configurations  
- `AgentConfig`: Agent behavior settings

## Performance Tips

1. **Use Deepgram**: Provides better STT accuracy than alternatives
2. **Optimize Instructions**: Keep agent instructions concise for faster responses
3. **Network**: Ensure stable, low-latency internet connection
4. **Hardware**: Use quality microphone and speakers/headphones

## Security Considerations

- Keep API keys secure and never commit them to version control
- Use environment variables for all sensitive configuration
- Regularly rotate API keys
- Monitor API usage and set appropriate limits

## Support

For issues and questions:
1. Check the troubleshooting section above
2. Review [LiveKit Documentation](https://docs.livekit.io/)
3. Check [OpenAI API Documentation](https://platform.openai.com/docs)

## License

This project is provided as-is for educational and development purposes.

---

**Happy voice coding!** 🚀

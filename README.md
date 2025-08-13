# Voice-Controlled Smart Lamp Project

A voice-activated smart lamp control system that uses speech recognition, natural language processing, and Model Context Protocol (MCP) for device control.

## 🏗️ Project Structure

```
lamp-control/
├── app.py                      # Main Flask application
├── mcp_server.py              # MCP server for lamp control tools
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── recordings/                # Temporary audio file storage
│   └── temp_audio.wav        # (Generated during runtime)
└── lamp_state/               # Lamp state persistence
    └── state.json            # Current lamp state (on/off)
```

### File Descriptions

#### `app.py` - Main Application
- **Flask web server** that handles HTTP requests
- **Audio processing** using Faster-Whisper for speech-to-text
- **Natural language processing** with Ollama LLM
- **MCP integration** for tool execution
- **REST API endpoints** for lamp control

#### `mcp_server.py` - Tool Server
- **MCP (Model Context Protocol) server** implementation
- **Lamp control functions**: turn on, turn off, get status
- **State persistence** using JSON file storage
- **FastMCP framework** for easy tool registration

#### Key Components

**Speech Recognition**: Converts audio input to text using OpenAI's Whisper model
**Language Understanding**: Uses Ollama (local LLM) to interpret commands
**Device Control**: MCP tools execute actual lamp control operations
**State Management**: JSON file tracks current lamp status

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+**
- **Ollama** installed and running locally
- **Audio recording capability** (microphone)

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd lamp-control
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install and setup Ollama**
   
   Download from: [https://ollama.ai](https://ollama.ai)
   
   ```bash
   # Pull required model
   ollama pull mistral:latest
   
   # Start Ollama service (if not auto-started)
   ollama serve
   ```

5. **Create required directories**
   ```bash
   mkdir recordings
   mkdir lamp_state
   ```

6. **Initialize lamp state**
   ```bash
   echo '{"lamp_state": "off"}' > lamp_state/state.json
   ```

## 📋 Requirements.txt

Create a `requirements.txt` file with these dependencies:

```txt
Flask==2.3.3
faster-whisper==0.10.0
langchain-ollama==0.1.0
langchain-mcp-adapters==0.1.0
fastmcp==0.2.0
asyncio-extras==1.3.2
aiofiles==23.2.1
requests==2.31.0
```

## 🖥️ Usage

### Starting the Application

1. **Start Ollama service** (if not running)
   ```bash
   ollama serve
   ```

2. **Run the Flask application**
   ```bash
   python app.py
   ```

3. **Application will be available at**: `http://localhost:5000`

### API Endpoints

#### POST `/process_audio`
**Process voice commands**
- Upload audio file (WAV format)
- Returns transcription and lamp control result

**Example using curl:**
```bash
curl -X POST -F "audio=@recording.wav" http://localhost:5000/process_audio
```

**Response:**
```json
{
  "command": "on",
  "transcription": "turn on the lamp",
  "lamp_state": "on",
  "tool_result": "Lamp turned on successfully.",
  "available_tools": ["turn_on_lamp", "turn_off_lamp", "get_lamp_state"]
}
```

#### GET `/lamp_state`
**Get current lamp status**
```bash
curl http://localhost:5000/lamp_state
```

**Response:**
```json
{
  "lamp_state": "on"
}
```

#### POST `/test`
**Test commands without audio**
```bash
curl -X POST -H "Content-Type: application/json" \
     -d '{"transcription": "turn off the light"}' \
     http://localhost:5000/test
```

#### GET `/tools`
**List available MCP tools**
```bash
curl http://localhost:5000/tools
```

### Voice Commands

The system recognizes these types of commands:

**Turn On Commands:**
- "Turn on the lamp"
- "Switch on the light"
- "Light on"
- "Turn on"

**Turn Off Commands:**
- "Turn off the lamp"
- "Switch off the light"
- "Light off"
- "Turn off"

**Status Commands:**
- "What's the lamp status?"
- "Is the light on?"
- "Check the lamp state"
- "How is the lamp?"

## 🔧 Configuration

### Paths Configuration

Update these paths in both files to match your setup:

**In `app.py`:**
```python
AUDIO_DIR = "E:/PROJECTS/lamp-control/recordings"          # Change this path
STATE_FILE = "E:/PROJECTS/lamp-control/lamp_state/state.json"  # Change this path
```

**In `mcp_server.py`:**
```python
STATE_FILE = "E:/PROJECTS/lamp-control/backend/lamp_state/state.json"  # Change this path
```

### Ollama Model Configuration

Change the model in `app.py` if needed:
```python
llm = ChatOllama(
    model="mistral:latest",  # Try: "llama3.1:latest", "qwen2.5:latest"
    base_url="http://localhost:11434",
    temperature=0
)
```

### Whisper Model Configuration

Adjust model size based on your hardware:
```python
models_to_try = ["small", "base", "tiny"]  # "small" is default
```

- **tiny**: Fastest, less accurate
- **base**: Balanced
- **small**: Better accuracy, slower
- **medium/large**: Best accuracy, much slower

## 🐛 Troubleshooting

### Common Issues

**1. "Unable to load any Whisper model"**
- Check internet connection (models download on first use)
- Try smaller model: change `models_to_try = ["tiny"]`
- Clear cache: `rm -rf ~/.cache/huggingface/hub/models--Systran--faster-whisper-*`

**2. "Error loading MCP tools"**
- Ensure `mcp_server.py` is in the same directory as `app.py`
- Check that `fastmcp` is installed: `pip install fastmcp`
- Verify Python path is correct

**3. "Connection refused" (Ollama)**
- Start Ollama: `ollama serve`
- Check if model is installed: `ollama list`
- Pull model if missing: `ollama pull mistral:latest`

**4. "FileNotFoundError" for state.json**
- Create directories: `mkdir lamp_state`
- Initialize state: `echo '{"lamp_state": "off"}' > lamp_state/state.json`
- Update paths in both Python files

### Debug Mode

Enable debug logging:
```python
# In app.py
app.run(host="0.0.0.0", port=5000, debug=True)
```

### Testing Without Audio

Use the test endpoint to verify functionality:
```bash
curl -X POST -H "Content-Type: application/json" \
     -d '{"transcription": "turn on"}' \
     http://localhost:5000/test
```

## 🏃‍♂️ Development

### Running in Development Mode

```bash
# Terminal 1: Start Ollama
ollama serve

# Terminal 2: Start Flask app
export FLASK_ENV=development  # Linux/macOS
set FLASK_ENV=development     # Windows
python app.py
```

### Adding New Commands

1. **Add tool function in `mcp_server.py`:**
   ```python
   async def dim_lamp(brightness: int) -> str:
       """Dims the lamp to specified brightness (0-100)."""
       # Implementation here
       return f"Lamp dimmed to {brightness}%"
   
   app.add_tool(dim_lamp)
   ```

2. **Update command detection in `app.py`:**
   ```python
   dim_keywords = ["dim", "brightness", "set to"]
   if any(keyword in transcription_lower for keyword in dim_keywords):
       # Handle dim command
   ```

## 📝 License

[Add your license information here]

## 🤝 Contributing

[Add contribution guidelines here]

## 📧 Support

[Add contact information or support resources here]

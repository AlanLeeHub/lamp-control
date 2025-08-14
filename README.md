# Voice-Controlled Smart Lamp Project

A voice-activated smart lamp control system that uses speech recognition, natural language processing, and Model Context Protocol (MCP) for device control.

## 🏗️ Project Structure

```
lamp-control/
├── backend/
|          |——app.py                      # Main Flask application
|          |—— mcp_server.py              # MCP server for lamp control tools
|—— frontend/
|          |——index.html
|          |——script.js
|          |——style.css
|          |——lamp_off.png
|          |——lamp_on.png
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
aiohappyeyeballs==2.6.1
aiohttp==3.12.15
aiosignal==1.4.0
annotated-types==0.7.0
anyio==4.10.0
asgiref==3.9.1
async-timeout==4.0.3
attrs==25.3.0
av==12.3.0
blinker==1.9.0
certifi==2025.8.3
cffi==1.17.1
charset-normalizer==3.4.3
click==8.2.1
colorama==0.4.6
coloredlogs==15.0.1
ctranslate2==4.6.0
exceptiongroup==1.3.0
faster-whisper==1.0.3
fastmcp==0.2.0
filelock==3.18.0
flask==3.0.3
flask-cors==6.0.1
flatbuffers==25.2.10
frozenlist==1.7.0
fsspec==2025.7.0
greenlet==3.2.4
h11==0.16.0
hf-xet==1.1.7
httpcore==1.0.9
httpx==0.27.2
httpx-sse==0.4.1
huggingface-hub==0.34.4
humanfriendly==10.0
idna==3.10
itsdangerous==2.2.0
jinja2==3.1.6
jsonpatch==1.33
jsonpointer==3.0.0
jsonschema==4.25.0
jsonschema-specifications==2025.4.1
langchain==0.3.3
langchain-core==0.3.63
langchain-mcp-adapters==0.1.0
langchain-ollama==0.2.0
langchain-text-splitters==0.3.8
langsmith==0.1.147
markdown-it-py==4.0.0
markupsafe==3.0.2
mcp==1.12.4
mdurl==0.1.2
mpmath==1.3.0
multidict==6.6.4
numpy==1.26.4
ollama==0.3.3
onnxruntime==1.22.1
orjson==3.11.1
packaging==24.2
propcache==0.3.2
protobuf==6.31.1
pycparser==2.22
pydantic==2.11.7
pydantic-core==2.33.2
pydantic-settings==2.10.1
pygments==2.19.2
pyreadline3==3.5.4
python-dotenv==1.1.1
python-multipart==0.0.20
pywin32==311
pyyaml==6.0.2
referencing==0.36.2
requests==2.32.4
requests-toolbelt==1.0.0
rich==14.1.0
rpds-py==0.27.0
setuptools==80.9.0
shellingham==1.5.4
sniffio==1.3.1
soundfile==0.12.1
sqlalchemy==2.0.43
sse-starlette==3.0.2
starlette==0.47.2
sympy==1.14.0
tenacity==8.5.0
tokenizers==0.21.4
tqdm==4.67.1
typer==0.16.0
typing-extensions==4.14.1
typing-inspection==0.4.1
urllib3==2.5.0
uvicorn==0.35.0
werkzeug==3.1.3
yarl==1.20.1
```

## 🖥️ Usage

### Starting the Application

1. **Start Ollama service** (if not running)
   ```bash
   ollama serve
   ```

2. **Run the Flask application**
   ```bash
   Please in frontend dir to run http.server:
   lamp-control\frontend>python -m http.server  8000
   
   You MUST be in the backend dir to ru app.y
   uv run app.py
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

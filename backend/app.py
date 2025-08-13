from flask import Flask, request, jsonify
from faster_whisper import WhisperModel
import ollama
from langchain_ollama import ChatOllama
from langchain_mcp_adapters.client import MultiServerMCPClient
import json
import os
import asyncio
import threading
from flask_cors import CORS  # Import CORS

# For ASGI compatibility (optional)
try:
    from asgiref.wsgi import WsgiToAsgi
    ASGI_AVAILABLE = True
except ImportError:
    ASGI_AVAILABLE = False

app = Flask(__name__)

CORS(app)  # This will allow all origins by default, or you can specify specific origins

# If you only want to allow specific origins, you can do:
# CORS(app, resources={r"/process_audio": {"origins": "http://localhost:8000"}})

# Initialize Faster-Whisper model with fallback options
def initialize_whisper_model():
    """Initialize Whisper model with fallback options"""
    models_to_try = ["small", "base", "tiny"]
    
    for model_size in models_to_try:
        try:
            print(f"Trying to load {model_size} model...")
            return WhisperModel(model_size, device="cpu", compute_type="int8")
        except RuntimeError as e:
            print(f"Failed to load {model_size} model: {e}")
            # Clear cache for this model
            import shutil
            cache_dir = os.path.expanduser(f"~/.cache/huggingface/hub/models--Systran--faster-whisper-{model_size}")
            if os.path.exists(cache_dir):
                print(f"Clearing cache for {model_size} model...")
                shutil.rmtree(cache_dir)
            continue
    
    raise RuntimeError("Unable to load any Whisper model")

whisper_model = initialize_whisper_model()

# Initialize Ollama with LangChain - use a model that supports function calling
# Try: llama3.1, mistral-nemo, or qwen2.5
llm = ChatOllama(
    model="mistral:latest",  # or "mistral-nemo", "qwen2.5:latest"
    base_url="http://localhost:11434",
    temperature=0
)

# Path to store temporary audio files and lamp state
current_dir = os.path.dirname(os.path.abspath(__file__))
current_dir = os.path.dirname(current_dir)
AUDIO_DIR = "\\".join([current_dir,'recordings'])   #"E:/PROJECTS/lamp-control/recordings"
STATE_FILE = "\\".join([current_dir,'lamp_state','state.json'])  #E:\\PROJECTS\\lamp-control\\lamp_state\\state.json"

if not os.path.exists(AUDIO_DIR):
    os.makedirs(AUDIO_DIR)

# MCP Client configuration - use absolute path
import sys
current_dir = os.path.dirname(os.path.abspath(__file__))
mcp_server_path = os.path.join(current_dir, "mcp_server.py")

MCP_CONFIG = {
    "lamp-control": {
        "command":  "python",  # Use current Python interpreter
        "args": [mcp_server_path],
        "transport": "stdio",
        "cwd": current_dir
    }
}

# Initialize MCP client
mcp_client = MultiServerMCPClient(MCP_CONFIG)

# Global variables to store tools
mcp_tools = []
llm_with_tools = None

async def load_mcp_tools():
    """Load MCP tools asynchronously"""
    global mcp_tools
    try:
        print("Attempting to connect to MCP server...")
        
        # Check if mcp_server.py exists
        if not os.path.exists(mcp_server_path):
            print("Error: mcp_server.py not found in current directory")
            return
            
        mcp_tools = await mcp_client.get_tools()
        print(f"Loaded {len(mcp_tools)} MCP tools")
        for tool in mcp_tools:
            print(f"- {tool.name}: {tool.description}")
    except Exception as e:
        print(f"Error loading MCP tools: {e}")
        import traceback
        traceback.print_exc()
        mcp_tools = []

# Helper function to run async code in sync context
def run_async(coro):
    """Run an async coroutine in a synchronous context"""
    try:
        # Try to get the current event loop
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If loop is running, create a new thread with a new loop
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(lambda: asyncio.run(coro))
                return future.result()
        else:
            return loop.run_until_complete(coro)
    except RuntimeError:
        # No event loop exists, create a new one
        return asyncio.run(coro)

async def execute_tool_async(tool, args=None):
    """Execute a tool asynchronously and return the result"""
    if args is None:
        args = {}
    try:
        result = await tool.ainvoke(args)
        return str(result)  # Convert to string to ensure JSON serialization
    except Exception as e:
        return f"Error executing tool: {str(e)}"

# Load tools at startup
def initialize_mcp():
    global mcp_tools, llm_with_tools
    
    # Check if mcp_server.py exists before trying to load
    if not os.path.exists(mcp_server_path):
        print(f"Error: mcp_server.py not found at {mcp_server_path}")
        print("Please make sure mcp_server.py is in the same directory as app.py")
        llm_with_tools = llm
        return
    
    print(f"Found MCP server at: {mcp_server_path}")
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(load_mcp_tools())
    
    # Bind tools to LLM after loading
    if mcp_tools:
        llm_with_tools = llm.bind_tools(mcp_tools)
        print(f"LLM bound with {len(mcp_tools)} tools")
    else:
        llm_with_tools = llm
        print("No tools loaded, using LLM without tools")
    loop.close()

# Run MCP initialization in a separate thread
mcp_thread = threading.Thread(target=initialize_mcp, daemon=True)
mcp_thread.start()
mcp_thread.join()  # Wait for initialization to complete

@app.route("/process_audio", methods=["POST"])
def process_audio():
    # Save the uploaded audio file
    audio_file = request.files["audio"]
    audio_path = os.path.join(AUDIO_DIR, "temp_audio.wav")
    audio_file.save(audio_path)

    # Transcribe audio
    segments, _ = whisper_model.transcribe(audio_path, beam_size=5)
    transcription = " ".join([segment.text for segment in segments]).lower().strip()

    # Process transcription with Ollama and MCP tools
    prompt = f"""You are a voice assistant that controls a smart lamp using available tools.

User said: "{transcription}"

Available tools:
- turn_on_lamp: Use this to turn the lamp ON
- turn_off_lamp: Use this to turn the lamp OFF  
- get_lamp_state: Use this to check current lamp status

Instructions:
- If user wants to turn lamp on (words like: "on", "turn on", "light on", "switch on"), call turn_on_lamp
- If user wants to turn lamp off (words like: "off", "turn off", "light off", "switch off"), call turn_off_lamp
- If user asks about lamp status (words like: "status", "state", "how is", "what is"), call get_lamp_state
- You MUST use one of the available tools. Do not respond with text only.

Analyze the user's command and call the appropriate tool."""
    
    try:
        # Debug: Print available tools and response
        print(f"Available tools: {[tool.name for tool in mcp_tools]}")
        print(f"Transcription: '{transcription}'")
        
        if llm_with_tools is None:
            raise Exception("LLM not initialized properly")
            
        response = llm_with_tools.invoke(prompt)
        
        print(f"Response type: {type(response)}")
        print(f"Response content: {response.content if hasattr(response, 'content') else 'No content'}")
        print(f"Has tool_calls: {hasattr(response, 'tool_calls')}")
        if hasattr(response, 'tool_calls'):
            print(f"Tool calls: {response.tool_calls}")
        print(f"Response attributes: {[attr for attr in dir(response) if not attr.startswith('_')]}")
        
        # Handle tool call response
        command = "no_action"
        tool_result = None
        
        if hasattr(response, "tool_calls") and response.tool_calls:
            tool_call = response.tool_calls[0]
            tool_name = tool_call["name"]
            
            # Execute the tool
            if tool_name in ["turn_on_lamp", "turn_off_lamp", "get_lamp_state"]:
                # Find the tool and execute it asynchronously
                for tool in mcp_tools:
                    if tool.name == tool_name:
                        tool_result = run_async(execute_tool_async(tool, tool_call.get("args", {})))
                        break
                
                if tool_name == "turn_on_lamp":
                    command = "on"
                elif tool_name == "turn_off_lamp":
                    command = "off"
                elif tool_name == "get_lamp_state":
                    command = "status"
        else:
            # Fallback: Manual command detection if function calling fails
            print("No tool calls detected, using manual detection...")
            transcription_lower = transcription.lower()
            
            # Detect turn on commands
            on_keywords = ["turn on", "switch on", "light on", "on", "enable", "start"]
            # Detect turn off commands  
            off_keywords = ["turn off", "switch off", "light off", "off", "disable", "stop"] 
            # Detect status commands
            status_keywords = ["status", "state", "how is", "what is", "check"]            

            if any(keyword in transcription_lower for keyword in on_keywords):
                # Execute turn_on_lamp manually
                for tool in mcp_tools:
                    if tool.name == "turn_on_lamp":
                        tool_result = run_async(execute_tool_async(tool))
                        command = "on"
                        print(f"Manual detection: turning lamp on")
                        break
            
            elif any(keyword in transcription_lower for keyword in off_keywords):
                # Execute turn_off_lamp manually
                for tool in mcp_tools:
                    if tool.name == "turn_off_lamp":
                        tool_result = run_async(execute_tool_async(tool))
                        command = "off"
                        print(f"Manual detection: turning lamp off")
                        break
            
            elif any(keyword in transcription_lower for keyword in status_keywords):
                # Execute get_lamp_state manually
                for tool in mcp_tools:
                    if tool.name == "get_lamp_state":
                        tool_result = run_async(execute_tool_async(tool))
                        command = "status"
                        print(f"Manual detection: checking lamp state")
                        break
                    
    except Exception as e:
        print(f"Error processing with LLM: {e}")
        command = "error"
        tool_result = str(e)

    # Read current lamp state
    print("Looking for file at:", STATE_FILE)
    print("File exists:", os.path.exists(STATE_FILE))
    print("Current working directory:", os.getcwd())   
    try:
        with open(STATE_FILE, "r",encoding='utf-8') as f:
            lamp_state = json.load(f)["lamp_state"]
    except (FileNotFoundError, json.JSONDecodeError, KeyError):
        lamp_state = "unknown"

    # Clean up audio file
    if os.path.exists(audio_path):
        os.remove(audio_path)

    return jsonify({
        "command": command, 
        "transcription": transcription, 
        "lamp_state": lamp_state,
        "tool_result": tool_result,
        "Access-Control-Allow-Origin": "http://localhost:8000",
        "available_tools": [tool.name for tool in mcp_tools]
    })

@app.route("/lamp_state", methods=["GET"])
def get_current_lamp_state():
    """Direct endpoint to get lamp state without audio processing"""
    try:
        with open(STATE_FILE, "r") as f:
            lamp_state = json.load(f)["lamp_state"]
    except (FileNotFoundError, json.JSONDecodeError, KeyError):
        lamp_state = "unknown"
    return jsonify({"lamp_state": lamp_state})

@app.route("/tools", methods=["GET"])
def list_tools():
    """Endpoint to list available MCP tools"""
    return jsonify({
        "tools": [
            {
                "name": tool.name,
                "description": tool.description
            }
            for tool in mcp_tools
        ]
    })

@app.route("/test", methods=["POST"])
def test_command():
    """Test endpoint to manually test commands without audio"""
    data = request.get_json()
    test_transcription = data.get("transcription", "").lower()
    
    command = "no_action"
    tool_result = None
    
    # Manual command detection for testing
    on_keywords = ["turn on", "switch on", "light on", "on", "enable", "start"]
    off_keywords = ["turn off", "switch off", "light off", "off", "disable", "stop"]
    status_keywords = ["status", "state", "how is", "what is", "check"]
    
    if any(keyword in test_transcription for keyword in on_keywords):
        for tool in mcp_tools:
            if tool.name == "turn_on_lamp":
                tool_result = run_async(execute_tool_async(tool))
                command = "on"
                break
    elif any(keyword in test_transcription for keyword in off_keywords):
        for tool in mcp_tools:
            if tool.name == "turn_off_lamp":
                tool_result = run_async(execute_tool_async(tool))
                command = "off"
                break
    elif any(keyword in test_transcription for keyword in status_keywords):
        for tool in mcp_tools:
            if tool.name == "get_lamp_state":
                tool_result = run_async(execute_tool_async(tool))
                command = "status"
                break
    
    # Read current lamp state
    try:
        with open(STATE_FILE, "r") as f:
            lamp_state = json.load(f)["lamp_state"]
    except:
        lamp_state = "unknown"
    
    return jsonify({
        "command": command,
        "transcription": test_transcription,
        "lamp_state": lamp_state,
        "tool_result": tool_result,
        "Access-Control-Allow-Origin": "http://localhost:8000"
    })

if __name__ == "__main__":
    print(f"Starting Flask app with MCP integration...")
    print(f"Loaded {len(mcp_tools)} MCP tools")
    app.run(host="0.0.0.0", port=5000, debug=True)

# For ASGI deployment (e.g., with Uvicorn)
if ASGI_AVAILABLE:
    asgi_app = WsgiToAsgi(app)
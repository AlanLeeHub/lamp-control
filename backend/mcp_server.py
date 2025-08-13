import json
import os
from fastmcp import FastMCP

# Path to store lamp state
#"E:/PROJECTS/lamp-control/lamp_state/state.json"
current_dir = os.path.dirname(os.path.abspath(__file__))
current_dir = os.path.dirname(current_dir)
STATE_FILE = "\\".join([current_dir,'lamp_state','state.json'])

# Ensure state file exists
if not os.path.exists(STATE_FILE):
    with open(STATE_FILE, "w") as f:
        json.dump({"lamp_state": "off"}, f)

# Initialize FastMCP server
app = FastMCP()

# Define tools as plain functions

async def turn_on_lamp() -> str:
    """Turns the lamp on."""
    with open(STATE_FILE, "r+") as f:
        state = json.load(f)
        state["lamp_state"] = "on"
        f.truncate(0)
        f.seek(0)
        json.dump(state, f)
    return "Lamp turned on successfully."

async def turn_off_lamp() -> str:
    """Turns the lamp off."""
    with open(STATE_FILE, "r+") as f:
        state = json.load(f)
        state["lamp_state"] = "off"
        f.truncate(0)
        f.seek(0)
        json.dump(state, f)
    return "Lamp turned off successfully."

async def get_lamp_state() -> str:
    """Gets the current lamp state."""
    with open(STATE_FILE, "r") as f:
        state = json.load(f)
        return f"Lamp is currently {state['lamp_state']}."

# Register plain functions
app.add_tool(turn_on_lamp)
app.add_tool(turn_off_lamp)
app.add_tool(get_lamp_state)

if __name__ == "__main__":
    app.run(transport="stdio")

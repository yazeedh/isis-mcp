import os
import re
from mcp.server.fastmcp import FastMCP
from netmiko import ConnectHandler
from dotenv import load_dotenv

# Load credentials from your .env
load_dotenv()

mcp = FastMCP("ISIS-Network-Agent")

def get_router_connection():
    return ConnectHandler(
        device_type="cisco_ios",
        host=os.getenv("ROUTER_IP"),
        username=os.getenv("ROUTER_USER"),
        password=os.getenv("ROUTER_PASS"),
        secret=os.getenv("ROUTER_SECRET"),
        # Passed directly to bypass the modern ssh-rsa restriction
        disabled_algorithms={"pubkeys": ["rsa-sha2-512", "rsa-sha2-256"]}
    )

# --- READ TOOLS ---

@mcp.tool()
def get_device_info() -> str:
    """Retrieves the hostname, version, and uptime of the router."""
    with get_router_connection() as conn:
        conn.enable()
        return conn.send_command("show version | include uptime|Software")

@mcp.tool()
def get_isis_neighbors() -> str:
    """Shows all active IS-IS adjacencies."""
    with get_router_connection() as conn:
        conn.enable()
        return conn.send_command("show isis neighbors")

@mcp.tool()
def get_interfaces() -> str:
    """Lists all interfaces and their current IP/Status."""
    with get_router_connection() as conn:
        conn.enable()
        return conn.send_command("show ip interface brief")

# --- WRITE TOOLS ---

@mcp.tool()
def configure_isis_net(net_id: str) -> str:
    """Configures the IS-IS NET. Format: 49.0001.1921.6800.0001.00"""
    if not re.match(r"^49(\.[0-9A-Fa-f]{4}){3,}\.00$", net_id):
        return "Error: Invalid IS-IS NET format."

    with get_router_connection() as conn:
        conn.enable()
        config_commands = ["router isis", f"net {net_id}"]
        output = conn.send_config_set(config_commands)
        return f"Configuration applied successfully:\n{output}"

@mcp.tool()
def set_interface_state(interface: str, state: str) -> str:
    """Enables (up) or Disables (down) a specific interface."""
    if state not in ["up", "down"]:
        return "Error: State must be 'up' or 'down'."
    
    cmd = "no shutdown" if state == "up" else "shutdown"
    with get_router_connection() as conn:
        conn.enable()
        config_commands = [f"interface {interface}", cmd]
        output = conn.send_config_set(config_commands)
        return f"Interface {interface} set to {state}.\n{output}"

if __name__ == "__main__":
    mcp.run()
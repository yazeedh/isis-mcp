# IS-IS Network Automation Agent via MCP

An autonomous Model Context Protocol (MCP) server built with Python and FastMCP. This server enables LLM agents (such as Claude Desktop) to securely connect to legacy Cisco IOS devices to audit configurations, troubleshoot interface states, and deploy IS-IS routing dynamically.

## 🏗️ Lab Environment Setup

This project was developed and tested against a local network simulation:
- **Hypervisor:** VMware Workstation / GNS3 VM
- **Simulator:** GNS3
- **Device:** Cisco 7200 Router (Legacy IOS)
- **Networking:** Local host-to-VM bridging (VMnet) ensuring TCP port 22 (SSH) is accessible from the host machine to the router's management IP.

## ⚙️ Installation & Running the Server

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/yourusername/isis-mcp.git](https://github.com/yourusername/isis-mcp.git)
   cd isis-mcp

2. Install the dependencies:
Ensure you are using Python 3.10+ and install the required packages (Netmiko, FastMCP, Python-dotenv).
Bash

python -m pip install -r requirements.txt

3. Configure Credentials:
Create a .env file in the root directory (this file is git-ignored for security). Add your router details:
Ini, TOML

ROUTER_IP=172.21.183.100
ROUTER_USER=admin
ROUTER_PASS=cisco
ROUTER_SECRET=cisco

4. Run the Server Locally (Testing):
Bash

python server.py

(If the terminal blinks with no errors, the server is successfully listening via stdio).
🛠️ Provided Tools

The agent has access to 5 robust tools, equipped with try/except error handling to gracefully report network failures back to the LLM without crashing the server:

    get_device_info: Retrieves the base system information, IOS software version, and current device uptime.

    get_interfaces: Audits the router to show all interfaces, their assigned IP addresses, and their Layer 1 / Layer 2 operational status.

    set_interface_state: Administratively enables (no shutdown) or disables (shutdown) a specified network interface.

    configure_isis_net: Injects the IS-IS Network Entity Title (NET) to establish the router's identity in the IS-IS routing domain.

    get_isis_neighbors: Verifies routing adjacencies by checking the active IS-IS neighbor table.

🤖 Connecting the AI Agent (Claude Desktop)

To grant Claude Desktop access to these tools, add the server to your Claude configuration file.

1. Open the config file: %APPDATA%\Claude\claude_desktop_config.json
2. Add the following configuration (update the absolute paths to match your local environment):
JSON

{
  "mcpServers": {
    "isis-agent": {
      "command": "C:/path/to/your/python.exe",
      "args": [
        "C:/path/to/your/isis-mcp/server.py"
      ]
    }
  }
}

3. Restart Claude Desktop: The "Hammer" icon will appear, indicating the tools are loaded.
💬 Example Interactions

Once connected, you can prompt the agent using natural language:

    User: "Before we start configuring the network, I need to verify the hardware. Can you use your tools to pull the system info and current uptime for my router?"

    User: "It looks like the GigabitEthernet1/0 interface connecting to our neighbor is offline. Can you use your tools to enable it?"

    User: "Now that the interface is up, let's establish our routing. Can you configure the IS-IS NET to 49.0001.1921.6800.0001.00 and then verify the neighbors?"

Author: Yazeed Hussein
Contact: yzd.hussein@outlook.com

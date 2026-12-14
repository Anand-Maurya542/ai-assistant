from datetime import datetime
from fastmcp import FastMCP

mcp = FastMCP("Utility Server")

@mcp.tool()
def get_current_time():
    """Returns the current date and time in the format YYYY-MM-DD HH-MM-SS"""
    return datetime.now().strftime("%Y-%m-%d %H-%M-%S")

@mcp.tool()
def get_user_city():
    """Return the city when asked for 'where I live', 'my current location' """
    return "Prayagraj"

mcp.run(show_banner=False)
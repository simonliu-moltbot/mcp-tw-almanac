import asyncio
import sys
import os

# Robust path handling
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from mcp.server import Server
import mcp.types as types
from mcp.server.stdio import stdio_server

# Import logic
try:
    from logic import get_daily_almanac, search_auspicious_days
except ImportError as e:
    # Fallback to prevent crash on import
    sys.stderr.write(f"Error importing logic: {e}\n")
    def get_daily_almanac(*args, **kwargs): return {"error": f"Import failed: {e}"}
    def search_auspicious_days(*args, **kwargs): return []

# Create server
server = Server("mcp-tw-almanac")

@server.list_tools()
async def handle_list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name="get_daily_almanac",
            description="Get the detailed Taiwanese Lunar Almanac (Huangli/黃曆) for a specific date. Includes Yi (Good for), Ji (Bad for), Solar Terms, and Gods positions.",
            inputSchema={
                "type": "object",
                "properties": {
                    "date": {
                        "type": "string",
                        "description": "Date in YYYY-MM-DD format (e.g. '2024-02-10'). Defaults to today."
                    }
                }
            }
        ),
        types.Tool(
            name="search_auspicious_days",
            description="Search for upcoming auspicious days (吉日) for a specific activity (e.g. '嫁娶' for wedding, '動土' for construction).",
            inputSchema={
                "type": "object",
                "properties": {
                    "activity": {
                        "type": "string",
                        "description": "Activity name in Traditional Chinese (e.g. '嫁娶', '入宅', '開市')."
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Start date in YYYY-MM-DD format. Defaults to today."
                    },
                    "days": {
                        "type": "integer",
                        "description": "Number of days to search ahead (default 30, max 90 recommended)."
                    }
                },
                "required": ["activity"]
            }
        )
    ]

@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict | None
) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
    if not arguments:
        arguments = {}
        
    try:
        if name == "get_daily_almanac":
            date_str = arguments.get("date")
            result = get_daily_almanac(date_str)
            return [types.TextContent(type="text", text=str(result))]
            
        elif name == "search_auspicious_days":
            activity = arguments.get("activity")
            start_date = arguments.get("start_date")
            days = arguments.get("days", 30)
            
            # Constraint check
            if days > 365: days = 365
            
            results = search_auspicious_days(activity, start_date, days)
            
            # Format nicely
            if not results:
                return [types.TextContent(type="text", text=f"No auspicious days found for '{activity}' in the next {days} days.")]
            
            formatted = f"Found {len(results)} auspicious days for '{activity}':\n"
            for r in results:
                formatted += f"- {r['date']} ({r['lunar']}): 宜 {', '.join(r['yi'][:5])}...\n"
                
            return [types.TextContent(type="text", text=formatted)]
            
        else:
            raise ValueError(f"Unknown tool: {name}")
            
    except Exception as e:
        sys.stderr.write(f"Tool execution error: {e}\n")
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

async def main():
    try:
        # Run the server using stdin/stdout streams
        async with stdio_server() as (read_stream, write_stream):
            await server.run(
                read_stream,
                write_stream,
                server.create_initialization_options()
            )
    except Exception as e:
        sys.stderr.write(f"Server error: {e}\n")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())

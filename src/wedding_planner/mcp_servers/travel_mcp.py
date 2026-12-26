import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient


client = MultiServerMCPClient(
    {
        "kiwi": {
            "transport": "http",
            "url": "https://mcp.kiwi.com"
        }
    }
)


async def get_flight_tools():
    """ get flight tools from Kiwi MCP server """
    return await client.get_tools()



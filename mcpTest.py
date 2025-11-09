#!/usr/bin/env python3
import asyncio
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def search_web(query, limit=5):
    """Search the web using the MCP server"""
    
    server_params = StdioServerParameters(
        command="node",
        args=["/home/terry/mcp/web-search-mcp-0.3.2/dist/index.js"],
        env={
            # Increase timeout for Brave
            #"DEFAULT_TIMEOUT": "15000",  # 15 seconds instead of 10
            
            # Ensure browsers run headless
            "BROWSER_HEADLESS": "true",
            
            # Limit concurrent browsers to reduce load
            "MAX_BROWSERS": "1",
            
            # Optional: Disable Brave entirely by only using chromium
            # "BROWSER_TYPES": "chromium",
            
            # Enable better logging
            "DEBUG_BROWSER_LIFECYCLE": "false",

            "FORCE_MULTI_ENGINE_SEARCH": "false"
        }
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            result = await session.call_tool(
                "full-web-search",
                arguments={
                    "query": query,
                    "limit": limit,
                    "includeContent": True
                }
            )
            
            return result

if __name__ == "__main__":
    result = asyncio.run(search_web("advancements in robotics", limit=3))
    print("\n=== RESULTS ===")
    
    # Extract the actual content from the CallToolResult object
    for item in result.content:
        print(item.text)

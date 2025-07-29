#!/usr/bin/env python3
"""Test de debug pour search_entities."""

import asyncio
import json
import logging
from mcp import ClientSession
from mcp.client.sse import sse_client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_debug_search():
    """Teste l'outil de debug search_entities."""
    
    server_url = "http://localhost:8000/sse/"
    
    try:
        async with sse_client(server_url) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                
                # Tester le debug search_entities
                logger.info("🐞 Test de debug search_entities...")
                result = await session.call_tool("debug_search_entities", {})
                
                if result.content:
                    data = json.loads(result.content[0].text)
                    logger.info("✅ Debug search_entities:")
                    for key, value in data.items():
                        logger.info(f"   {key}: {value}")
                else:
                    logger.error("❌ Pas de contenu dans la réponse")
                    
    except Exception as e:
        logger.error(f"❌ Erreur: {e}")

if __name__ == "__main__":
    asyncio.run(test_debug_search()) 
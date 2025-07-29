#!/usr/bin/env python3
"""Test simple pour l'outil test_simple."""

import asyncio
import json
import logging
from mcp import ClientSession
from mcp.client.sse import sse_client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_simple_tool():
    """Teste l'outil simple."""
    
    server_url = "http://localhost:8000/sse/"
    
    try:
        async with sse_client(server_url) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                
                # Tester l'outil simple
                logger.info("🧪 Test de l'outil simple...")
                result = await session.call_tool("test_simple", {})
                
                logger.info(f"📤 Réponse brute: {result}")
                
                if result.content:
                    logger.info(f"✅ Contenu: {result.content[0].text}")
                else:
                    logger.error("❌ Pas de contenu dans la réponse")
                    
    except Exception as e:
        logger.error(f"❌ Erreur: {e}")

if __name__ == "__main__":
    asyncio.run(test_simple_tool()) 
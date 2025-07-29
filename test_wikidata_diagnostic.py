#!/usr/bin/env python3
"""Test de diagnostic Wikidata."""

import asyncio
import json
import logging
from mcp import ClientSession
from mcp.client.sse import sse_client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_wikidata_diagnostic():
    """Teste l'outil de diagnostic Wikidata."""
    
    server_url = "http://localhost:8000/sse/"
    
    try:
        async with sse_client(server_url) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                
                # Tester le diagnostic Wikidata
                logger.info("🧪 Test de diagnostic Wikidata...")
                result = await session.call_tool("test_wikidata_connection", {})
                
                if result.content:
                    data = json.loads(result.content[0].text)
                    logger.info("✅ Diagnostic Wikidata:")
                    for key, value in data.items():
                        logger.info(f"   {key}: {value}")
                else:
                    logger.error("❌ Pas de contenu dans la réponse")
                    
    except Exception as e:
        logger.error(f"❌ Erreur: {e}")

if __name__ == "__main__":
    asyncio.run(test_wikidata_diagnostic()) 
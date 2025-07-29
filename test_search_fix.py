#!/usr/bin/env python3
"""Test rapide pour search_entities corrigé."""

import asyncio
import json
import logging
from mcp import ClientSession
from mcp.client.sse import sse_client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_search_fix():
    """Teste search_entities après correction."""
    
    server_url = "http://localhost:8000/sse/"
    
    try:
        async with sse_client(server_url) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                
                # Test search_entities
                logger.info("🔍 Test search_entities avec Einstein...")
                result = await session.call_tool("search_entities", {"query": "Einstein", "limit": 3})
                
                if result.content:
                    data = json.loads(result.content[0].text)
                    logger.info(f"✅ Trouvé {len(data)} entités:")
                    for entity in data[:2]:
                        logger.info(f"   - {entity.get('label', 'N/A')} ({entity.get('id', 'N/A')})")
                        logger.info(f"     Description: {entity.get('description', 'N/A')}")
                else:
                    logger.error("❌ Pas de contenu dans la réponse")
                    
    except Exception as e:
        logger.error(f"❌ Erreur: {e}")

if __name__ == "__main__":
    asyncio.run(test_search_fix()) 
#!/usr/bin/env python3
"""
Client de test simple pour notre serveur MCP Wikidata web.

Ce script se connecte au serveur MCP via SSE et teste les outils Wikidata.
"""

import asyncio
import json
import logging
from typing import Dict, Any

import httpx
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.sse import sse_client

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_mcp_server():
    """Teste notre serveur MCP Wikidata via SSE."""
    
    server_url = "http://localhost:8000/sse/"
    
    logger.info(f"🔗 Connexion au serveur MCP: {server_url}")
    
    try:
        # Se connecter au serveur MCP via SSE
        async with sse_client(server_url) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                
                # Initialiser la session MCP
                await session.initialize()
                logger.info("✅ Session MCP initialisée")
                
                # Lister les outils disponibles
                tools = await session.list_tools()
                logger.info(f"🛠️  Outils disponibles: {[tool.name for tool in tools.tools]}")
                
                # Test 1: Rechercher des entités
                logger.info("\n🔍 Test 1: Recherche d'entités 'Einstein'")
                try:
                    result = await session.call_tool(
                        "search_entities",
                        {"query": "Einstein", "limit": 3}
                    )
                    
                    if result.content:
                        data = json.loads(result.content[0].text)
                        logger.info(f"✅ Trouvé {len(data)} entités:")
                        for entity in data[:2]:  # Afficher les 2 premiers
                            logger.info(f"   - {entity.get('label', 'N/A')} ({entity.get('id', 'N/A')})")
                    
                except Exception as e:
                    logger.error(f"❌ Erreur lors de la recherche: {e}")
                
                # Test 2: Récupérer une entité spécifique (Albert Einstein = Q937)
                logger.info("\n📄 Test 2: Récupération de l'entité Q937 (Albert Einstein)")
                try:
                    result = await session.call_tool(
                        "get_entity",
                        {"entity_id": "Q937", "language": "fr"}
                    )
                    
                    if result.content:
                        data = json.loads(result.content[0].text)
                        logger.info(f"✅ Entité récupérée: {data.get('label', 'N/A')}")
                        if 'description' in data:
                            logger.info(f"   Description: {data['description']}")
                    
                except Exception as e:
                    logger.error(f"❌ Erreur lors de la récupération: {e}")
                
                # Test 3: Requête SPARQL simple
                logger.info("\n🔍 Test 3: Requête SPARQL pour les prix Nobel de physique")
                sparql_query = """
                SELECT ?person ?personLabel WHERE {
                  ?person wdt:P166 wd:Q38104.  # Prix Nobel de physique
                  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
                }
                LIMIT 3
                """
                
                try:
                    result = await session.call_tool(
                        "simple_sparql_query",
                        {"query": sparql_query}
                    )
                    
                    if result.content:
                        data = json.loads(result.content[0].text)
                        logger.info(f"✅ Requête SPARQL exécutée, {len(data)} résultats:")
                        for item in data[:2]:
                            logger.info(f"   - {item.get('personLabel', {}).get('value', 'N/A')}")
                    
                except Exception as e:
                    logger.error(f"❌ Erreur lors de la requête SPARQL: {e}")
                
                logger.info("\n🎉 Tests terminés avec succès!")
                
    except Exception as e:
        logger.error(f"❌ Erreur de connexion au serveur MCP: {e}")
        logger.info("💡 Vérifiez que le serveur web MCP est en cours d'exécution")


async def main():
    """Point d'entrée principal."""
    logger.info("🧪 Démarrage des tests du serveur MCP Wikidata web")
    await test_mcp_server()


if __name__ == "__main__":
    asyncio.run(main()) 
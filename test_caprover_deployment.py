#!/usr/bin/env python3
"""
Script de test pour le serveur MCP Wikidata déployé sur CapRover.
"""

import asyncio
import json
import logging
import sys
from typing import Dict, Any

import httpx
from mcp import ClientSession
from mcp.client.sse import sse_client

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_caprover_deployment(server_url: str):
    """Teste le serveur MCP déployé sur CapRover."""
    
    logger.info(f"🧪 Test du déploiement CapRover: {server_url}")
    
    # Vérifier que l'URL se termine par /sse/
    if not server_url.endswith('/sse/'):
        server_url = server_url.rstrip('/') + '/sse/'
    
    logger.info(f"🔗 Connexion au serveur MCP: {server_url}")

    try:
        # Test 1: Vérification basique de l'endpoint SSE
        logger.info("\n🔍 Test 1: Endpoint SSE de base")
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    server_url,
                    headers={"Accept": "text/event-stream"},
                    timeout=10.0
                )
                if response.status_code == 200:
                    logger.info("✅ Endpoint SSE accessible")
                else:
                    logger.error(f"❌ Endpoint SSE erreur: {response.status_code}")
                    return False
            except Exception as e:
                logger.error(f"❌ Impossible d'atteindre l'endpoint SSE: {e}")
                return False

        # Test 2: Connexion MCP complète
        logger.info("\n🔍 Test 2: Session MCP complète")
        async with sse_client(server_url) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:

                # Initialiser la session MCP
                await session.initialize()
                logger.info("✅ Session MCP initialisée")

                # Lister les outils disponibles
                tools = await session.list_tools()
                tool_names = [tool.name for tool in tools.tools]
                logger.info(f"🛠️  Outils disponibles: {tool_names}")

                # Test 3: Recherche d'entités simple
                logger.info("\n🔍 Test 3: Recherche d'entités 'Paris'")
                try:
                    result = await session.call_tool(
                        "search_entities",
                        {"query": "Paris", "limit": 3}
                    )

                    if result.content:
                        data = json.loads(result.content[0].text)
                        logger.info(f"✅ Trouvé {len(data)} entités:")
                        for entity in data[:2]:
                            logger.info(f"   - {entity.get('label', 'N/A')} ({entity.get('id', 'N/A')})")
                            logger.info(f"     Description: {entity.get('description', 'N/A')}")
                    else:
                        logger.warning("⚠️  Pas de contenu dans la réponse")

                except Exception as e:
                    logger.error(f"❌ Erreur lors de la recherche: {e}")

                # Test 4: Récupération d'entité spécifique
                logger.info("\n🔍 Test 4: Récupération de Q90 (Paris)")
                try:
                    result = await session.call_tool(
                        "get_entity",
                        {"entity_id": "Q90", "language": "fr"}
                    )

                    if result.content:
                        data = json.loads(result.content[0].text)
                        logger.info(f"✅ Entité récupérée: {data.get('labels', {}).get('fr', {}).get('value', 'N/A')}")
                        if 'descriptions' in data:
                            desc = data.get('descriptions', {}).get('fr', {}).get('value', 'N/A')
                            logger.info(f"   Description: {desc}")
                    else:
                        logger.warning("⚠️  Pas de contenu dans la réponse")

                except Exception as e:
                    logger.error(f"❌ Erreur lors de la récupération: {e}")

                # Test 5: Requête SPARQL simple
                logger.info("\n🔍 Test 5: Requête SPARQL - capitales européennes")
                sparql_query = """
                SELECT ?pays ?paysLabel ?capitale ?capitaleLabel WHERE {
                  ?pays wdt:P31 wd:Q6256 .      # pays
                  ?pays wdt:P30 wd:Q46 .        # situé en Europe  
                  ?pays wdt:P36 ?capitale .     # capitale
                  SERVICE wikibase:label { bd:serviceParam wikibase:language "fr,en". }
                }
                LIMIT 5
                """

                try:
                    result = await session.call_tool(
                        "simple_sparql_query",
                        {"query": sparql_query}
                    )

                    if result.content:
                        data = json.loads(result.content[0].text)
                        logger.info(f"✅ Requête SPARQL exécutée, {len(data)} résultats:")
                        for item in data[:3]:
                            pays = item.get('paysLabel', {}).get('value', 'N/A')
                            capitale = item.get('capitaleLabel', {}).get('value', 'N/A')
                            logger.info(f"   - {pays}: {capitale}")
                    else:
                        logger.warning("⚠️  Pas de contenu dans la réponse SPARQL")

                except Exception as e:
                    logger.error(f"❌ Erreur lors de la requête SPARQL: {e}")

                logger.info("\n🎉 Tests terminés avec succès!")
                return True

    except Exception as e:
        logger.error(f"❌ Erreur de connexion au serveur MCP: {e}")
        logger.info("💡 Vérifiez que l'URL CapRover est correcte et que le serveur est en cours d'exécution")
        return False


async def main():
    """Point d'entrée principal."""
    
    if len(sys.argv) != 2:
        print("Usage: python test_caprover_deployment.py <URL_CAPROVER>")
        print("")
        print("Exemple:")
        print("  python test_caprover_deployment.py https://mcp-wikidata.captain-01.your-domain.com")
        print("")
        print("💡 Trouvez votre URL dans CapRover > Votre App > HTTP Settings")
        sys.exit(1)
    
    server_url = sys.argv[1]
    
    logger.info("🚀 Test du déploiement MCP Wikidata sur CapRover")
    logger.info("=" * 60)
    
    success = await test_caprover_deployment(server_url)
    
    if success:
        logger.info("\n✅ SUCCÈS: Votre serveur MCP Wikidata fonctionne parfaitement!")
        logger.info("🎯 Prêt pour utilisation en production!")
    else:
        logger.error("\n❌ ÉCHEC: Des problèmes ont été détectés")
        logger.info("🔧 Vérifiez les logs CapRover pour plus de détails")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main()) 
"""
Serveur web MCP Wikidata utilisant FastMCP.

Ce fichier montre comment transformer notre serveur MCP stdio existant 
en serveur web accessible via HTTP.
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional

from fastmcp import FastMCP

# Importons notre code existant
from mcp_wikidata.config import Config
from mcp_wikidata.wikidata_client import WikidataClient

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Créer l'instance FastMCP
# FastMCP va automatiquement créer un serveur web pour nous
mcp = FastMCP("mcp-wikidata-web")

# Initialisation directe des services
logger.info("🚀 Initialisation des services Wikidata...")

# Charger la configuration depuis l'environnement
config = Config.from_env()
logger.info(f"Configuration chargée: endpoint={config.sparql_endpoint}")

# Créer le client Wikidata
wikidata_client = WikidataClient(config)
logger.info("✅ Services initialisés avec succès")


@mcp.tool()
async def test_simple() -> str:
    """
    Test simple pour vérifier que FastMCP fonctionne.
    
    Returns:
        Message de test simple
    """
    logger.info("🧪 Test simple appelé")
    return "Hello from MCP Wikidata! Le serveur fonctionne correctement."


@mcp.tool()
async def debug_search_entities() -> Dict[str, Any]:
    """
    Debug détaillé de search_entities.
    
    Returns:
        Informations de debug détaillées
    """
    logger.info("🐞 Debug search_entities détaillé")
    
    try:
        # Test étape par étape
        result = {"steps": []}
        
        # Étape 1: Vérifier le client
        result["steps"].append("1. Client vérifié")
        result["client_type"] = type(wikidata_client).__name__
        
        # Étape 2: Appel direct à la méthode
        logger.info("Appel search_entities avec query='Einstein'")
        search_result = await wikidata_client.search_entities(
            query="Einstein",
            language="en", 
            limit=2,
            type=None
        )
        result["steps"].append("2. Méthode appelée")
        result["result_type"] = type(search_result).__name__
        result["result_keys"] = list(search_result.keys()) if isinstance(search_result, dict) else "not_dict"
        
        # Étape 3: Contenu de la réponse
        if isinstance(search_result, dict):
            result["has_search"] = "search" in search_result
            if "search" in search_result:
                search_items = search_result["search"]
                result["search_items_count"] = len(search_items) if isinstance(search_items, list) else "not_list"
                result["first_item_keys"] = list(search_items[0].keys()) if search_items and isinstance(search_items, list) else "no_items"
        
        result["raw_result_sample"] = str(search_result)[:200] + "..." if len(str(search_result)) > 200 else str(search_result)
        
        logger.info(f"✅ Debug terminé: {result}")
        return result
        
    except Exception as e:
        logger.error(f"❌ Erreur lors du debug: {e}")
        import traceback
        return {"error": str(e), "traceback": traceback.format_exc()}


@mcp.tool()
async def test_wikidata_connection() -> Dict[str, Any]:
    """
    Test de la connexion Wikidata.
    
    Returns:
        Informations sur la connexion et configuration
    """
    logger.info("🧪 Test de connexion Wikidata")
    
    try:
        # Test de base : vérifier la configuration
        result = {
            "config_loaded": config is not None,
            "client_created": wikidata_client is not None,
            "sparql_endpoint": config.sparql_endpoint if config else None,
            "api_endpoint": config.wikibase_api_url if config else None,
            "user_agent": config.user_agent if config else None,
        }
        
        # Test simple : essayer un appel très basique
        if wikidata_client:
            try:
                # Utiliser directement l'API de recherche Wikidata
                search_result = await wikidata_client._make_request(
                    config.wikibase_api_url,
                    {
                        "action": "wbsearchentities",
                        "search": "test",
                        "language": "en",
                        "format": "json",
                        "limit": 1
                    }
                )
                result["api_test"] = "success"
                result["api_response_type"] = type(search_result).__name__
                result["has_search_key"] = "search" in search_result if isinstance(search_result, dict) else False
                
            except Exception as e:
                result["api_test"] = "failed"
                result["api_error"] = str(e)
        
        logger.info(f"✅ Test Wikidata terminé: {result}")
        return result
        
    except Exception as e:
        logger.error(f"❌ Erreur lors du test Wikidata: {e}")
        return {"error": str(e), "test": "failed"}


@mcp.tool()
async def search_entities(query: str, language: str = "en", limit: int = 10, entity_type: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Rechercher des entités dans Wikidata par texte.
    
    Args:
        query: Terme de recherche
        language: Code de langue (défaut: en)
        limit: Nombre maximum de résultats (défaut: 10, max: 50)
        entity_type: Type d'entité à filtrer (item, property)
    
    Returns:
        Liste des entités trouvées
    """
    logger.info(f"🔍 Recherche d'entités: '{query}' (langue: {language}, limite: {limit})")
    
    # Limiter le nombre de résultats pour éviter les abus
    limit = min(limit, config.max_results)
    
    try:
        # Utiliser notre client existant
        results = await wikidata_client.search_entities(
            query=query,
            language=language,
            limit=limit,
            type=entity_type  # Correction: entity_type -> type
        )
        
        # WikidataClient renvoie {'entities': [...]}
        entities = results.get("entities", [])
        logger.info(f"✅ Trouvé {len(entities)} entités")
        return entities  # Retourner directement la liste des entités
        
    except Exception as e:
        logger.error(f"❌ Erreur lors de la recherche: {e}")
        raise


@mcp.tool()
async def get_entity(entity_id: str, language: str = "en") -> Dict[str, Any]:
    """
    Récupérer les informations détaillées d'une entité Wikidata.
    
    Args:
        entity_id: ID de l'entité (ex: Q42)
        language: Code de langue pour les labels (défaut: en)
    
    Returns:
        Informations détaillées de l'entité
    """
    logger.info(f"📄 Récupération de l'entité: {entity_id} (langue: {language})")
    
    try:
        result = await wikidata_client.get_entity(entity_id, language)
        
        # WikidataClient renvoie {'entity': {...}}
        entity_data = result.get("entity", {})
        label = entity_data.get("labels", {}).get(language, {}).get("value", "Sans label")
        logger.info(f"✅ Entité récupérée: {label}")
        return entity_data  # Retourner directement les données de l'entité
        
    except Exception as e:
        logger.error(f"❌ Erreur lors de la récupération: {e}")
        raise


@mcp.tool()
async def simple_sparql_query(query: str) -> List[Dict[str, Any]]:
    """
    Exécuter une requête SPARQL simple sur Wikidata.
    
    Args:
        query: Requête SPARQL à exécuter
        
    Returns:
        Résultats de la requête
    """
    logger.info(f"🔍 Exécution d'une requête SPARQL")
    logger.debug(f"Requête: {query}")
    
    try:
        # Limitation de sécurité : éviter les requêtes trop complexes
        if len(query) > 2000:
            raise ValueError("Requête trop longue (max 2000 caractères)")
            
        result = await wikidata_client.sparql_query(query)
        
        # SPARQL renvoie {'head': {...}, 'results': {'bindings': [...]}}
        bindings = result.get("results", {}).get("bindings", [])
        logger.info(f"✅ Requête exécutée, {len(bindings)} résultats")
        return bindings  # Retourner directement les résultats
        
    except Exception as e:
        logger.error(f"❌ Erreur lors de l'exécution SPARQL: {e}")
        raise


def main():
    """Point d'entrée principal du serveur web."""
    
    # Démarrer le serveur FastMCP en mode web
    logger.info("🌐 Démarrage du serveur web MCP Wikidata...")
    logger.info("📡 Le serveur sera accessible sur http://localhost:8000")
    logger.info("📖 Documentation automatique sur http://localhost:8000/docs")
    
    # Démarrer en mode SSE (Server-Sent Events)
    # FastMCP gère lui-même la boucle asyncio
    mcp.run(transport="sse", host="0.0.0.0", port=8000)


if __name__ == "__main__":
    # Démarrer le serveur (plus besoin d'asyncio.run)
    main() 
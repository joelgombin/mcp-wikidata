# 🌍 MCP Wikidata Server

Un serveur [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) pour accéder aux données de Wikidata via des outils IA.

## ✨ Fonctionnalités

- 🔍 **Recherche d'entités** dans Wikidata
- 📄 **Récupération détaillée** d'informations d'entités
- 🔎 **Requêtes SPARQL** sur la base de connaissances Wikidata
- 🌐 **Serveur web** avec transport SSE (Server-Sent Events)
- 🐳 **Déploiement Docker** prêt pour CapRover
- ⚡ **FastMCP** pour des performances optimales

## 🚀 Déploiement rapide

### Avec CapRover (recommandé)

1. **Connecter votre repo Git à CapRover**
2. **CapRover détecte automatiquement** la configuration
3. **Votre serveur MCP est déployé** avec SSL et domaine automatique !

### Avec Docker

```bash
# Configuration simplifiée pour CapRover
docker-compose -f docker-compose.caprover.yml up -d

# Configuration complète pour développement
docker-compose up -d
```

## 🛠️ Outils MCP disponibles

| Outil | Description | Exemple |
|-------|-------------|---------|
| `search_entities` | Rechercher des entités par texte | `"Einstein"` → Albert Einstein, Einstein (famille), etc. |
| `get_entity` | Récupérer les détails d'une entité | `Q937` → Toutes les données d'Albert Einstein |
| `simple_sparql_query` | Exécuter des requêtes SPARQL | Prix Nobel, relations, etc. |

## 📖 Documentation

- **[Guide de déploiement](DEPLOYMENT.md)** - Instructions complètes
- **[Configuration Docker](README-DOCKER.md)** - Guide rapide Docker
- **[Model Context Protocol](https://modelcontextprotocol.io/)** - Documentation MCP

## 🔧 Développement local

```bash
# 1. Cloner le projet
git clone <votre-repo>
cd mcp-wikidata

# 2. Installer les dépendances
pip install -e .

# 3. Démarrer le serveur web
cd app
python web_server.py

# 4. Tester via SSE
curl -H "Accept: text/event-stream" http://localhost:8000/sse/
```

## ⚙️ Configuration

Variables d'environnement disponibles :

```env
# Serveur
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO

# Wikidata
WIKIDATA_USER_AGENT=MCP-Wikidata/1.0.0
WIKIDATA_RATE_LIMIT=60
WIKIDATA_TIMEOUT=30
WIKIDATA_MAX_RESULTS=50
```

Voir `environment.example` pour la liste complète.

## 🧪 Tests

```bash
# Test des configurations Docker
./scripts/test-docker.sh

# Test du serveur MCP
python test_mcp_web_client.py
```

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Client MCP    │◄──►│  FastMCP Server │◄──►│   Wikidata API  │
│  (IA Assistant) │    │   (SSE/HTTP)    │    │   + SPARQL      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

- **Client MCP** : Assistant IA utilisant le protocole MCP
- **FastMCP Server** : Notre serveur web avec transport SSE
- **Wikidata** : Base de connaissances interrogée via API REST et SPARQL

## 📝 Licence

MIT License - Voir [LICENSE](LICENSE)

## 🤝 Contribution

Les contributions sont les bienvenues ! Voir les issues GitHub pour les fonctionnalités demandées.

## 🔗 Liens utiles

- [Wikidata](https://www.wikidata.org/) - Base de connaissances libre
- [SPARQL](https://www.w3.org/TR/sparql11-query/) - Langage de requête
- [FastMCP](https://gofastmcp.com/) - Framework MCP pour Python
- [CapRover](https://caprover.com/) - Plateforme de déploiement
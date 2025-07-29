#!/bin/bash
set -e

# Activer l'environnement virtuel
source /app/venv/bin/activate

# Variables d'environnement par défaut
export HOST=${HOST:-0.0.0.0}
export PORT=${PORT:-8000}
export LOG_LEVEL=${LOG_LEVEL:-INFO}

# Log de démarrage
echo "🚀 Démarrage du serveur MCP Wikidata Web"
echo "📡 Host: $HOST"
echo "🔌 Port: $PORT" 
echo "📊 Log Level: $LOG_LEVEL"
echo "🌐 Environment: ${ENVIRONMENT:-production}"

# Vérifier les variables d'environnement critiques
if [ -z "$WIKIDATA_USER_AGENT" ]; then
    echo "⚠️  WIKIDATA_USER_AGENT non défini, utilisation de la valeur par défaut"
    export WIKIDATA_USER_AGENT="MCP-Wikidata-Docker/1.0.0"
fi

# Démarrer le serveur
cd /app
exec python app/web_server.py 
# Dockerfile pour MCP Wikidata Web Server
# Optimisé pour la production avec CapRover

# ============================================================================
# Stage 1: Builder - Installation des dépendances
# ============================================================================
FROM python:3.11-slim as builder

# Installer les dépendances système pour la compilation
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Créer un utilisateur non-root pour la build
RUN useradd --create-home --shell /bin/bash builder
USER builder
WORKDIR /home/builder

# Copier les fichiers de configuration Python
COPY --chown=builder:builder pyproject.toml README.md ./

# Copier le package source pour pip install
COPY --chown=builder:builder mcp_wikidata/ ./mcp_wikidata/

# Installer les dépendances dans un environnement virtuel
RUN python -m venv /home/builder/venv
ENV PATH="/home/builder/venv/bin:$PATH"

# Mise à jour de pip et installation des dépendances
RUN pip install --upgrade pip setuptools wheel
RUN pip install -e . --no-cache-dir

# ============================================================================
# Stage 2: Runtime - Image finale légère
# ============================================================================
FROM python:3.11-slim as runtime

# Metadonnées de l'image
LABEL maintainer="MCP Wikidata Team"
LABEL description="MCP Wikidata Web Server - FastMCP with SSE transport"
LABEL version="1.0.0"

# Installer uniquement les dépendances runtime nécessaires
RUN apt-get update && apt-get install -y \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Créer un utilisateur non-root pour la sécurité
RUN groupadd --gid 1000 mcpuser \
    && useradd --uid 1000 --gid mcpuser --shell /bin/bash --create-home mcpuser

# Définir le répertoire de travail
WORKDIR /app

# Copier l'environnement virtuel depuis le builder
COPY --from=builder --chown=mcpuser:mcpuser /home/builder/venv /app/venv

# Copier le code source de l'application
COPY --chown=mcpuser:mcpuser app/ ./app/
COPY --chown=mcpuser:mcpuser mcp_wikidata/ ./mcp_wikidata/
COPY --chown=mcpuser:mcpuser pyproject.toml ./

# Créer un script de démarrage
RUN cat > /app/start.sh << 'EOF'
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
EOF

# Rendre le script exécutable et ajuster l'ownership
RUN chmod +x /app/start.sh && chown mcpuser:mcpuser /app/start.sh

# Changer vers l'utilisateur non-root
USER mcpuser

# Configurer l'environnement Python
ENV PATH="/app/venv/bin:$PATH" \
    PYTHONPATH="/app" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Variables d'environnement par défaut
ENV HOST=0.0.0.0 \
    PORT=8000 \
    LOG_LEVEL=INFO \
    WIKIDATA_USER_AGENT="MCP-Wikidata-Docker/1.0.0" \
    WIKIDATA_RATE_LIMIT=60 \
    WIKIDATA_TIMEOUT=30 \
    WIKIDATA_CACHE_TTL=3600 \
    WIKIDATA_MAX_RESULTS=50

# Exposer le port
EXPOSE 8000

# Health check pour Docker et CapRover
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:${PORT}/sse/ -H "Accept: text/event-stream" || exit 1

# Point d'entrée
CMD ["/app/start.sh"] 
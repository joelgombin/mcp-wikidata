#!/bin/bash

# Script de test Docker pour MCP Wikidata Web Server
# Usage: ./scripts/test-docker.sh

set -e

echo "🐳 Test de la configuration Docker pour MCP Wikidata Web Server"
echo "=============================================================="

# Couleurs pour les messages
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Fonction de log coloré
log_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

log_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

log_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Vérifier si Docker est installé et en cours d'exécution
check_docker() {
    log_info "Vérification de Docker..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker n'est pas installé"
        exit 1
    fi
    
    if ! docker info &> /dev/null; then
        log_error "Docker daemon n'est pas en cours d'exécution"
        log_info "Démarrez Docker Desktop ou le service Docker"
        exit 1
    fi
    
    log_success "Docker est opérationnel"
}

# Test du build Docker
test_build() {
    log_info "Test du build Docker..."
    
    # Build de l'image
    docker build -t mcp-wikidata-web:test . || {
        log_error "Échec du build Docker"
        exit 1
    }
    
    log_success "Build Docker réussi"
}

# Test du démarrage du container
test_container() {
    log_info "Test du démarrage du container..."
    
    # Démarrer le container en arrière-plan
    CONTAINER_ID=$(docker run -d -p 8001:8000 \
        -e LOG_LEVEL=INFO \
        -e WIKIDATA_USER_AGENT="MCP-Wikidata-Test/1.0.0" \
        mcp-wikidata-web:test)
    
    if [ -z "$CONTAINER_ID" ]; then
        log_error "Échec du démarrage du container"
        exit 1
    fi
    
    log_success "Container démarré: $CONTAINER_ID"
    
    # Attendre que le serveur soit prêt
    log_info "Attente du démarrage du serveur (30s max)..."
    for i in {1..30}; do
        if docker exec $CONTAINER_ID curl -f -s http://localhost:8000/sse/ -H "Accept: text/event-stream" &>/dev/null; then
            log_success "Serveur MCP opérationnel"
            break
        fi
        sleep 1
        if [ $i -eq 30 ]; then
            log_error "Timeout: le serveur n'a pas démarré"
            docker logs $CONTAINER_ID
            docker stop $CONTAINER_ID &>/dev/null
            docker rm $CONTAINER_ID &>/dev/null
            exit 1
        fi
    done
    
    # Test des outils MCP
    log_info "Test des outils MCP..."
    
    # Test basique d'accès SSE
    if curl -f -s --max-time 5 http://localhost:8001/sse/ -H "Accept: text/event-stream" >/dev/null; then
        log_success "Endpoint SSE accessible"
    else
        log_warning "Endpoint SSE non accessible depuis l'hôte"
    fi
    
    # Afficher les logs du container
    log_info "Logs du container:"
    docker logs $CONTAINER_ID | tail -10
    
    # Nettoyage
    log_info "Nettoyage..."
    docker stop $CONTAINER_ID &>/dev/null
    docker rm $CONTAINER_ID &>/dev/null
    
    log_success "Test du container terminé avec succès"
}

# Test de docker-compose
test_compose() {
    log_info "Test de Docker Compose..."
    
    if ! command -v docker-compose &> /dev/null; then
        log_warning "docker-compose n'est pas installé, test ignoré"
        return
    fi
    
    # Test de validation du fichier compose principal
    docker-compose config &>/dev/null || {
        log_error "Fichier docker-compose.yml invalide"
        exit 1
    }
    
    log_success "Fichier docker-compose.yml valide"
    
    # Test de validation du fichier compose CapRover
    docker-compose -f docker-compose.caprover.yml config &>/dev/null || {
        log_error "Fichier docker-compose.caprover.yml invalide"
        exit 1
    }
    
    log_success "Fichier docker-compose.caprover.yml valide"
    
    # Test de build via compose CapRover (recommandé)
    log_info "Build via docker-compose CapRover..."
    docker-compose -f docker-compose.caprover.yml build mcp-wikidata-web || {
        log_error "Échec du build via docker-compose CapRover"
        exit 1
    }
    
    log_success "Build docker-compose CapRover réussi"
}

# Test des profils docker-compose
test_profiles() {
    log_info "Test des profils docker-compose..."
    
    # Test des différents profils
    for profile in "cache" "proxy" "monitoring"; do
        log_info "Validation du profil: $profile"
        docker-compose --profile $profile config &>/dev/null || {
            log_error "Profil $profile invalide"
            exit 1
        }
        log_success "Profil $profile valide"
    done
}

# Vérification des fichiers de configuration
check_config_files() {
    log_info "Vérification des fichiers de configuration..."
    
    local files=(
        "Dockerfile"
        "docker-compose.yml"
        "docker-compose.caprover.yml"
        "captain-definition"
        ".dockerignore"
        "environment.example"
        "docker/nginx.conf"
        "docker/prometheus.yml"
        "DEPLOYMENT.md"
        "README-DOCKER.md"
    )
    
    for file in "${files[@]}"; do
        if [ -f "$file" ]; then
            log_success "✓ $file"
        else
            log_error "✗ $file manquant"
            exit 1
        fi
    done
}

# Menu principal
main() {
    echo ""
    echo "Que voulez-vous tester ?"
    echo "1) Vérification complète (recommandé)"
    echo "2) Vérification des fichiers seulement"
    echo "3) Build Docker seulement"
    echo "4) Test container complet"
    echo "5) Test docker-compose"
    echo "6) Quitter"
    echo ""
    
    read -p "Votre choix (1-6): " choice
    
    case $choice in
        1)
            check_config_files
            check_docker
            test_build
            test_container
            test_compose
            test_profiles
            echo ""
            log_success "🎉 Tous les tests sont passés avec succès !"
            log_info "Votre configuration Docker est prête pour le déploiement."
            ;;
        2)
            check_config_files
            log_success "✅ Tous les fichiers de configuration sont présents"
            ;;
        3)
            check_docker
            test_build
            ;;
        4)
            check_docker
            test_build
            test_container
            ;;
        5)
            check_docker
            test_compose
            test_profiles
            ;;
        6)
            log_info "Test annulé"
            exit 0
            ;;
        *)
            log_error "Choix invalide"
            exit 1
            ;;
    esac
}

# Vérifier si on est dans le bon répertoire
if [ ! -f "pyproject.toml" ] || [ ! -d "app" ]; then
    log_error "Ce script doit être exécuté depuis la racine du projet mcp-wikidata"
    exit 1
fi

# Lancer le menu principal
main 
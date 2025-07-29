# 🚀 Guide de Déploiement - MCP Wikidata Web Server

Ce guide explique comment déployer le serveur MCP Wikidata web en utilisant Docker et CapRover.

## 📋 Prérequis

- Docker et Docker Compose installés
- CapRover configuré (pour déploiement CapRover)
- Git installé

## 🤔 Reverse Proxy : CapRover vs Nginx (explication simple)

**Question** : Pourquoi avoir du Nginx si CapRover fait déjà reverse proxy ?

**Réponse** : Bonne question ! Voici la différence :

### 🛡️ CapRover (recommandé pour vous)
```
Internet → CapRover (Nginx intégré) → Votre app MCP
```
- **CapRover inclut déjà Nginx** pour vous
- **SSL automatique** avec Let's Encrypt
- **Domaines automatiques** (ex: `mcp-wikidata.votreserveur.com`)
- **Interface graphique** pour tout gérer
- **Rien à configurer** côté reverse proxy

### 🔧 Nginx manuel (si pas de CapRover)
```
Internet → Nginx (que vous configurez) → Votre app MCP
```
- **Vous devez configurer Nginx** vous-même
- **SSL manuel** (certificats à gérer)
- **Domaines manuels** (DNS à configurer)
- **Fichiers de config** à écrire

**🎯 Conclusion** : Avec CapRover, utilisez `docker-compose.caprover.yml` (sans Nginx) !

## 🐳 Déploiement avec Docker (Local)

### Déploiement simple

```bash
# 1. Cloner le projet
git clone <votre-repo>
cd mcp-wikidata

# 2. Pour CapRover (recommandé)
docker-compose -f docker-compose.caprover.yml up -d

# 3. Pour développement local avec options avancées
docker-compose up -d

# 4. Vérifier que le serveur fonctionne
curl -H "Accept: text/event-stream" http://localhost:8000/sse/
```

**💡 Note importante** : Si vous utilisez CapRover, vous n'avez PAS besoin de reverse proxy Nginx ! CapRover gère déjà tout ça automatiquement.

### Quelle configuration choisir ?

| Configuration | Usage | Reverse Proxy | SSL | Monitoring |
|---------------|-------|---------------|-----|------------|
| `docker-compose.caprover.yml` | **CapRover** | ✅ Automatique | ✅ Let's Encrypt | CapRover Dashboard |
| `docker-compose.yml` | Développement local | ❌ Aucun | ❌ Aucun | Optionnel |
| `docker-compose.yml --profile proxy` | VPS/Serveur custom | ✅ Nginx | ⚙️ Manuel | Optionnel |

### Déploiement avec profils optionnels (développement local uniquement)

```bash
# Avec cache Redis
docker-compose --profile cache up -d

# Avec reverse proxy Nginx (si pas de CapRover)
docker-compose --profile proxy up -d

# Avec monitoring Prometheus
docker-compose --profile monitoring up -d

# Tout ensemble
docker-compose --profile cache --profile proxy --profile monitoring up -d
```

## 🚢 Déploiement avec CapRover

### Méthode 1: Déploiement depuis Git (Recommandée)

1. **Connecter votre repository à CapRover**

```bash
# Dans CapRover, créer une nouvelle app
# Aller dans "Deployment" > "Deploy via Git"
# Configurer:
# - Repository: votre-repo-git
# - Branch: main
# - Username/Password: vos identifiants Git
```

2. **Configuration des variables d'environnement**

Dans CapRover > Votre App > "Environment Variables":

```env
# Configuration de base
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO
ENVIRONMENT=production

# Configuration Wikidata
WIKIDATA_USER_AGENT=MCP-Wikidata-CapRover/1.0.0
WIKIDATA_RATE_LIMIT=100
WIKIDATA_TIMEOUT=30
WIKIDATA_CACHE_TTL=3600
WIKIDATA_MAX_RESULTS=50
```

3. **Déployer**

Cliquer sur "Force Build" dans CapRover.

### Méthode 2: Déploiement par upload

```bash
# 1. Créer une archive tar
git archive --format=tar HEAD | gzip > app.tar.gz

# 2. Upload dans CapRover
# Aller dans CapRover > Votre App > "Deployment"
# Choisir "Deploy via Upload" et uploader app.tar.gz
```

### Méthode 3: Push d'image Docker

```bash
# 1. Construire l'image
docker build -t votre-registry/mcp-wikidata:latest .

# 2. Push vers votre registry
docker push votre-registry/mcp-wikidata:latest

# 3. Dans CapRover, déployer l'image
# Image Name: votre-registry/mcp-wikidata:latest
```

## ⚙️ Configuration Avancée

### Variables d'Environnement Complètes

Copiez `environment.example` vers `.env` et modifiez:

```bash
cp environment.example .env
# Éditer .env avec vos valeurs
```

### Configuration SSL avec CapRover

1. Dans CapRover > Votre App > "HTTP Settings":
   - Activer "HTTPS"
   - Configurer "Force HTTPS"
   - Ajouter votre domaine personnalisé

2. Configurer les redirections si nécessaire

### Mise à l'échelle (Scaling)

Dans CapRover > Votre App > "Scaling":
- Ajuster le nombre d'instances
- Configurer les limites de ressources CPU/RAM

## 🔍 Monitoring et Debugging

### Vérification de santé

```bash
# Health check simple
curl -f http://votre-domaine.com/sse/ -H "Accept: text/event-stream"

# Via Docker
docker exec mcp-wikidata-web curl -f http://localhost:8000/sse/ -H "Accept: text/event-stream"
```

### Logs

```bash
# Logs Docker Compose
docker-compose logs -f mcp-wikidata-web

# Logs CapRover
# Dans CapRover > Votre App > "App Logs"
```

### Test des outils MCP

```bash
# Utiliser les scripts de test
python test_mcp_web_client.py

# Test simple avec curl
curl -X POST http://votre-domaine.com/messages/ \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"initialize","params":{},"id":1}'
```

## 🔒 Sécurité

### Variables d'environnement sensibles

Ne jamais committer dans Git:
- Clés API
- Tokens secrets
- Mots de passe

Utiliser les "Secret Environment Variables" de CapRover.

### Firewall et réseau

- Exposer uniquement le port 8000 (ou votre port configuré)
- Utiliser HTTPS en production
- Configurer rate limiting si nécessaire

## 📊 Performance

### Optimisations recommandées

1. **Limites de ressources**
```yaml
# Dans docker-compose.yml
deploy:
  resources:
    limits:
      cpus: '1.0'
      memory: 512M
    reservations:
      cpus: '0.5'
      memory: 256M
```

2. **Configuration Wikidata**
```env
# Ajustez selon votre charge
WIKIDATA_RATE_LIMIT=100
WIKIDATA_TIMEOUT=30
WIKIDATA_MAX_RESULTS=50
```

3. **Cache (futur)**
```env
REDIS_ENABLED=true
REDIS_URL=redis://votre-redis:6379/0
```

## 🆘 Dépannage

### Problèmes courants

1. **Erreur de build Docker**
```bash
# Nettoyer le cache Docker
docker system prune -a
docker-compose build --no-cache
```

2. **Serveur ne démarre pas**
```bash
# Vérifier les logs
docker-compose logs mcp-wikidata-web

# Vérifier les variables d'environnement
docker-compose exec mcp-wikidata-web env | grep -i wikidata
```

3. **Problèmes de réseau**
```bash
# Tester la connectivité
docker-compose exec mcp-wikidata-web curl -I https://query.wikidata.org/sparql
```

4. **CapRover: Build échoue**
- Vérifier que `captain-definition` existe
- S'assurer que le Dockerfile est valide
- Vérifier les logs de build dans CapRover

### Support

- Issues GitHub: [lien vers vos issues]
- Documentation MCP: https://modelcontextprotocol.io/
- Documentation FastMCP: https://gofastmcp.com/

## 🔄 Mise à jour

### Docker Compose

```bash
git pull
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### CapRover

```bash
# Push votre code vers Git
git push origin main

# Dans CapRover, cliquer "Force Build"
```

## 📋 Checklist de déploiement

- [ ] Variables d'environnement configurées
- [ ] Domaine configuré (CapRover)
- [ ] HTTPS activé
- [ ] Health checks fonctionnels
- [ ] Tests MCP passent
- [ ] Logs monitoring configuré
- [ ] Backup plan défini
- [ ] Documentation équipe mise à jour 
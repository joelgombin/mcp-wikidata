# 🐳 Configuration Docker - Guide Rapide

## 🎯 Quelle configuration utiliser ?

### ✅ **Pour CapRover** (recommandé)
```bash
# Utiliser la configuration simplifiée
docker-compose -f docker-compose.caprover.yml up -d
```

**Pourquoi ?** CapRover gère déjà :
- ✅ Reverse proxy (Nginx intégré)
- ✅ SSL/HTTPS automatique
- ✅ Domaines personnalisés  
- ✅ Load balancing
- ✅ Monitoring basique

### 🛠️ **Pour développement local**
```bash
# Configuration de base
docker-compose up -d

# Avec options avancées
docker-compose --profile cache --profile monitoring up -d
```

### 🖥️ **Pour serveur VPS/custom**
```bash
# Avec reverse proxy Nginx
docker-compose --profile proxy up -d
```

## 📁 Fichiers disponibles

| Fichier | Usage | Description |
|---------|-------|-------------|
| `docker-compose.caprover.yml` | **CapRover** | Configuration simple, CapRover gère le reste |
| `docker-compose.yml` | Développement | Configuration complète avec options |
| `Dockerfile` | Tous | Image Docker optimisée |
| `captain-definition` | CapRover | Configuration de déploiement CapRover |

## 🚀 Déploiement rapide

### CapRover
1. Créer une app dans CapRover
2. Connecter votre repo Git
3. CapRover build automatiquement avec `captain-definition`
4. Configurer les variables d'environnement si besoin
5. C'est tout ! 🎉

### Local
```bash
git clone votre-repo
cd mcp-wikidata
docker-compose -f docker-compose.caprover.yml up -d
curl -H "Accept: text/event-stream" http://localhost:8000/sse/
```

## ❓ Questions fréquentes

**Q: Pourquoi deux fichiers docker-compose ?**  
R: `caprover.yml` est simplifié car CapRover gère déjà reverse proxy, SSL, etc.

**Q: Ai-je besoin de Nginx avec CapRover ?**  
R: Non ! CapRover inclut déjà Nginx configuré automatiquement.

**Q: Comment tester ma config ?**  
R: `./scripts/test-docker.sh` → choix 2 (vérification des fichiers)

## 📚 Documentation complète

Voir `DEPLOYMENT.md` pour les détails complets de déploiement. 
# 🧪 Guide de Test - Déploiement CapRover

## 🎯 Étapes de test de votre serveur MCP Wikidata

### **1. Trouver votre URL CapRover**

1. **Connectez-vous à CapRover**
2. **Cliquez sur votre app** `mcp-wikidata`
3. **Onglet "HTTP Settings"**
4. **Copiez l'URL** (exemple: `https://mcp-wikidata.captain-01.your-domain.com`)

### **2. Test rapide (curl)**

```bash
# Remplacez YOUR-URL par votre vraie URL CapRover
curl -H "Accept: text/event-stream" https://YOUR-URL/sse/
```

**✅ Résultat attendu :** Connexion réussie avec stream SSE

### **3. Test complet (Python)**

```bash
# Test automatisé avec tous les outils MCP
python test_caprover_deployment.py https://YOUR-URL
```

**✅ Ce script va tester :**
- 🔗 Connexion SSE
- 🛠️ Outils MCP disponibles  
- 🔍 Recherche d'entités (`search_entities`)
- 📄 Récupération d'entité (`get_entity`)
- 🔎 Requête SPARQL (`simple_sparql_query`)

### **4. Tests manuels via navigateur**

**Test SSE dans le navigateur :**
```
https://YOUR-URL/sse/
```

Vous devriez voir une connexion qui reste ouverte (stream).

### **5. Vérification des logs CapRover**

Dans CapRover > Votre App > **"App Logs"** :

**✅ Logs normaux :**
```
🚀 Démarrage du serveur MCP Wikidata Web
📡 Host: 0.0.0.0
🔌 Port: 8000
✅ Services initialisés avec succès
Starting MCP server 'mcp-wikidata-web' with transport 'sse'
```

**❌ Logs d'erreur à surveiller :**
- Erreurs de connexion Wikidata
- Erreurs de parsing JSON
- Timeouts

### **6. Test de performance**

```bash
# Test de charge basique
for i in {1..5}; do
  curl -s -H "Accept: text/event-stream" https://YOUR-URL/sse/ &
done
wait
```

### **7. Variables d'environnement (optionnel)**

Dans CapRover > Votre App > **"Environment Variables"** :

```env
# Configuration recommandée pour production
LOG_LEVEL=INFO
WIKIDATA_RATE_LIMIT=100
WIKIDATA_TIMEOUT=30
ENVIRONMENT=production
```

## 🔧 Dépannage

### **Problème : Connexion refusée**
- ✅ Vérifier que l'app est "Running" dans CapRover
- ✅ Vérifier l'URL (doit finir par `/sse/`)
- ✅ Vérifier les logs pour erreurs de démarrage

### **Problème : Timeout**
- ✅ Augmenter `WIKIDATA_TIMEOUT` à 60
- ✅ Vérifier connectivité depuis le serveur vers Wikidata

### **Problème : Outils MCP non trouvés**
- ✅ Vérifier que FastMCP démarre correctement
- ✅ Vérifier les imports dans les logs

## 🎉 Succès !

Si tous les tests passent :
- ✅ **Votre serveur MCP Wikidata est opérationnel !**
- ✅ **Prêt pour utilisation en production**
- ✅ **Accessible via HTTPS avec SSL automatique**

## 🚀 Prochaines étapes

1. **Configurer votre client MCP** pour utiliser l'URL CapRover
2. **Ajouter l'URL à vos outils IA** 
3. **Surveiller les performances** via CapRover Dashboard 
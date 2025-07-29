# 🔧 Configuration CapRover - Résolution problème nginx

## 🎯 Problème identifié

**Symptôme :** 404 avec nginx qui cherche des fichiers statiques
```
"/usr/share/nginx/html/sse/index.html" is not found
```

**Cause :** CapRover est configuré pour servir des fichiers statiques au lieu de faire du reverse proxy vers votre app Python.

## ✅ Solution étape par étape

### **1. Vérifier la configuration de l'app**

Dans **CapRover Dashboard** → **Votre app `mcp-wikidata`** :

#### **Onglet "HTTP Settings"**
```
✅ Port Number: 8000
✅ Container HTTP Port: 8000  
✅ Has Persistent Data: NO
✅ Enable HTTPS: YES (recommandé)
```

#### **Onglet "App Configs"**
```
✅ Instance Count: 1
✅ Node ID: (vide, ou votre choix)
✅ Captain Definition - Source: Git Repository (ou Manual)
```

### **2. Vérifier le mode de déploiement**

Dans **Onglet "Deployment"** :

❌ **NE PAS utiliser :**
- "Static Website"
- "One Click Apps" 

✅ **Utiliser :**
- "Deploy from Git Repository" 
- "Deploy via ImageName"
- "Deploy using Docker Compose"

### **3. Variables d'environnement**

**Onglet "App Configs" → "Environment Variables"** :

```env
# Ces variables sont CRITIQUES pour CapRover
HOST=0.0.0.0
PORT=8000
ENVIRONMENT=production

# Configuration Wikidata
WIKIDATA_USER_AGENT=MCP-Wikidata-CapRover/1.0.0
WIKIDATA_RATE_LIMIT=100
WIKIDATA_TIMEOUT=30
```

### **4. Configuration nginx (si nécessaire)**

Si le problème persiste, ajoutez une configuration nginx custom :

**Onglet "HTTP Settings" → "Edit Default Nginx Configurations"** :

```nginx
location /sse/ {
    proxy_pass http://<%- localDomain %>:<%- localPort %>/sse/;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    
    # Configuration SSE spécifique
    proxy_cache off;
    proxy_buffering off;
    proxy_read_timeout 24h;
    proxy_send_timeout 24h;
    
    # Headers SSE
    add_header Cache-Control "no-cache";
    add_header Connection "keep-alive";
}

# Redirection racine vers /sse/ (optionnel)
location = / {
    return 302 /sse/;
}
```

### **5. Test de la configuration**

#### **Test 1: Vérification interne**
Dans **CapRover** → **Votre app** → **"View Logs"** :

Recherchez ces lignes pour confirmer que l'app démarre :
```
✅ INFO: Uvicorn running on http://0.0.0.0:8000
✅ INFO: 127.0.0.1:xxxx - "GET /sse/ HTTP/1.1" 200 OK
```

#### **Test 2: Redéploiement**
1. **Onglet "Deployment"**
2. **"Force Rebuild and Deploy"**
3. Attendez le déploiement complet
4. Retestez avec curl

#### **Test 3: Curl externe**
```bash
curl -v -H "Accept: text/event-stream" https://your-app.your-domain.com/sse/
```

**✅ Résultat attendu :**
```
< HTTP/2 200 
< content-type: text/event-stream
< cache-control: no-cache
< connection: keep-alive
```

## 🔧 Dépannage avancé

### **Si le problème persiste :**

1. **Vérifiez les logs nginx CapRover :**
   ```bash
   # Dans CapRover SSH
   docker logs nginx-captain
   ```

2. **Redémarrez nginx CapRover :**
   ```bash
   # Dans CapRover SSH  
   docker restart nginx-captain
   ```

3. **Vérifiez la connectivité interne :**
   ```bash
   # Dans votre container
   curl -v http://localhost:8000/sse/
   ```

### **Alternative : Port personnalisé**

Si rien ne fonctionne, utilisez un port différent :

1. **Variables d'environnement :**
   ```
   PORT=8080
   ```

2. **HTTP Settings :**
   ```
   Container HTTP Port: 8080
   ```

3. **Redéployez**

## 🎉 Validation finale

Une fois configuré, testez avec :

```bash
# Test complet automatisé
python test_caprover_deployment.py https://your-app.your-domain.com

# Test rapide
curl -H "Accept: text/event-stream" https://your-app.your-domain.com/sse/
```

## 📚 Ressources CapRover

- [Documentation CapRover Nginx](https://caprover.com/docs/nginx-customization.html)
- [CapRover Environment Variables](https://caprover.com/docs/app-configuration.html)
- [Reverse Proxy CapRover](https://caprover.com/docs/reverse-proxy.html) 
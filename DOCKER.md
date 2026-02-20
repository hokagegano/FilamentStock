# 🐳 Guide Docker - FilamentStock

Guide complet pour déployer FilamentStock avec Docker et Docker Compose.

## 📋 Table des matières

1. [Prérequis](#prérequis)
2. [Installation rapide](#installation-rapide)
3. [Déploiement avec SQLite](#déploiement-avec-sqlite)
4. [Déploiement avec PostgreSQL](#déploiement-avec-postgresql)
5. [Configuration](#configuration)
6. [Commandes utiles](#commandes-utiles)
7. [Backups](#backups)
8. [Dépannage](#dépannage)
9. [Production](#production)

---

## Prérequis

### Obligatoires

- **Docker** 20.10+ installé
  - Linux: `curl -fsSL https://get.docker.com | sh`
  - Windows/Mac: [Docker Desktop](https://www.docker.com/products/docker-desktop)
  
- **Docker Compose** v2.0+ (inclus avec Docker Desktop)
  - Vérification: `docker compose version`

### Optionnels

- **Ollama** pour la reconnaissance d'étiquettes (installé sur l'hôte ou serveur distant)
- **Home Assistant** pour l'intégration Bambu Lab

---

## Installation rapide

### Méthode la plus simple (SQLite)

```bash
# 1. Cloner le dépôt
git clone https://github.com/VOTRE_USERNAME/filamentstock.git
cd filamentstock

# 2. Générer une clé secrète
openssl rand -hex 32

# 3. Créer le fichier .env
cp .env.docker.example .env
# Éditez .env et remplacez SECRET_KEY

# 4. Créer les répertoires de données
mkdir -p data/instance data/qrcodes data/labels data/uploads

# 5. Lancer l'application
docker compose up -d

# 6. Accéder à l'application (l'initialisation est automatique)
# Ouvrir http://localhost:5000
```

**OU utilisez le script automatique :**

```bash
./start-docker.sh
```

C'est tout ! 🎉

---

## Déploiement avec SQLite

Configuration par défaut, idéale pour :
- Déploiement simple
- Usage personnel
- Tests et développement

### Structure des fichiers

```
filamentstock/
├── docker-compose.yml
├── Dockerfile
├── .env
└── data/                   # Créé automatiquement
    ├── instance/           # Base de données SQLite
    ├── qrcodes/           # QR codes générés
    ├── labels/            # Photos d'étiquettes
    └── uploads/           # Uploads temporaires
```

### Lancement

```bash
# Créer les répertoires de données (première fois seulement)
mkdir -p data/instance data/qrcodes data/labels data/uploads

# Démarrer (l'initialisation de la base est automatique)
docker compose up -d

# Voir les logs
docker compose logs -f

# Arrêter
docker compose down
```

**Note :** La base de données SQLite est initialisée automatiquement au premier démarrage grâce au script `docker-entrypoint.sh`. Vous n'avez pas besoin d'exécuter `init_db.py` manuellement.

### Vérification

```bash
# Vérifier que le conteneur tourne
docker compose ps

# Doit afficher :
# NAME                  STATUS              PORTS
# filamentstock-app     Up (healthy)        0.0.0.0:5000->5000/tcp
```

Accédez à http://localhost:5000

---

## Déploiement avec PostgreSQL

Configuration recommandée pour :
- Production
- Usage multi-utilisateurs
- Grandes quantités de données

### Lancement

```bash
# Utiliser le fichier docker-compose avec PostgreSQL
docker compose -f docker-compose.postgres.yml up -d

# La base de données est initialisée automatiquement
# Attendre que les services soient "healthy"
docker compose -f docker-compose.postgres.yml ps

# Voir les logs
docker compose -f docker-compose.postgres.yml logs -f
```

### Configuration PostgreSQL

Dans `.env` :
```env
POSTGRES_PASSWORD=votre-mot-de-passe-securise-ici
SECRET_KEY=votre-cle-secrete-ici
```

### Accès à la base de données

```bash
# Se connecter à PostgreSQL
docker compose -f docker-compose.postgres.yml exec postgres psql -U filamentstock -d filamentstock

# Lister les tables
\dt

# Quitter
\q
```

---

## Configuration

### Fichier .env

Le fichier `.env` contient toutes les configurations :

```env
# Obligatoire
SECRET_KEY=votre-cle-secrete-generee-avec-openssl

# PostgreSQL (si utilisé)
POSTGRES_PASSWORD=mot-de-passe-securise

# Ollama (optionnel)
OLLAMA_BASE_URL=http://host.docker.internal:11434
OLLAMA_MODEL=llama3.2-vision:11b

# Home Assistant (optionnel)
HOME_ASSISTANT_URL=http://192.168.1.100:8123
HOME_ASSISTANT_TOKEN=votre-token-longue-duree
```

### Générer une clé secrète

```bash
# Linux/Mac
openssl rand -hex 32

# Windows (PowerShell)
-join ((48..57) + (65..70) | Get-Random -Count 64 | % {[char]$_})

# Python
python -c "import secrets; print(secrets.token_hex(32))"
```

### Changer le port

Par défaut, FilamentStock écoute sur le port 5000.

Pour changer (ex: 8080) :

**Éditez `docker-compose.yml` :**
```yaml
ports:
  - "8080:5000"  # Port hôte:Port conteneur
```

Puis redémarrez :
```bash
docker compose down
docker compose up -d
```

### Configuration Ollama

Si Ollama est installé sur votre machine hôte :
```env
OLLAMA_BASE_URL=http://host.docker.internal:11434
```

Si Ollama est sur un autre serveur :
```env
OLLAMA_BASE_URL=http://192.168.1.50:11434
```

---

## Commandes utiles

### Gestion des conteneurs

```bash
# Démarrer
docker compose up -d

# Arrêter
docker compose down

# Redémarrer
docker compose restart

# Voir les logs
docker compose logs -f

# Logs d'un service spécifique
docker compose logs -f filamentstock

# Vérifier l'état
docker compose ps

# Statistiques (CPU, RAM)
docker stats
```

### Exécuter des commandes

```bash
# Shell dans le conteneur
docker compose exec filamentstock bash

# Initialiser la base de données
docker compose exec filamentstock python init_db.py

# Créer une migration
docker compose exec filamentstock flask db migrate -m "description"

# Appliquer les migrations
docker compose exec filamentstock flask db upgrade

# Shell Python interactif
docker compose exec filamentstock python
```

### Mise à jour

```bash
# 1. Arrêter l'application
docker compose down

# 2. Récupérer les dernières modifications
git pull

# 3. Reconstruire l'image
docker compose build --no-cache

# 4. Redémarrer
docker compose up -d

# 5. Appliquer les migrations si nécessaire
docker compose exec filamentstock flask db upgrade
```

### Nettoyage

```bash
# Supprimer les conteneurs
docker compose down

# Supprimer les conteneurs ET les volumes (⚠️ supprime la base de données)
docker compose down -v

# Nettoyer les images inutilisées
docker system prune -a
```

---

## Backups

### Backup avec SQLite

Les données sont dans `./data/`. Sauvegardez ce dossier :

```bash
# Backup manuel
tar -czf backup-$(date +%Y%m%d).tar.gz data/

# Backup automatique quotidien (cron)
0 2 * * * cd /chemin/vers/filamentstock && tar -czf backups/backup-$(date +\%Y\%m\%d).tar.gz data/
```

### Backup avec PostgreSQL

```bash
# Export de la base de données
docker compose -f docker-compose.postgres.yml exec postgres pg_dump -U filamentstock filamentstock > backup.sql

# Restauration
docker compose -f docker-compose.postgres.yml exec -T postgres psql -U filamentstock filamentstock < backup.sql
```

### Backup complet

```bash
#!/bin/bash
# backup.sh - Script de backup complet

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="backups"
mkdir -p $BACKUP_DIR

# Backup des données
tar -czf $BACKUP_DIR/data_$DATE.tar.gz data/

# Backup de la configuration
cp .env $BACKUP_DIR/.env_$DATE

# Backup PostgreSQL (si utilisé)
if [ -f docker-compose.postgres.yml ]; then
    docker compose -f docker-compose.postgres.yml exec postgres pg_dump -U filamentstock filamentstock > $BACKUP_DIR/postgres_$DATE.sql
fi

echo "Backup terminé : $BACKUP_DIR/"
```

---

## Dépannage

### Le conteneur ne démarre pas

```bash
# Voir les logs détaillés
docker compose logs

# Vérifier la configuration
docker compose config

# Reconstruire l'image
docker compose build --no-cache
docker compose up -d
```

### Erreur "port already in use"

Le port 5000 est déjà utilisé. Changez le port dans `docker-compose.yml` :
```yaml
ports:
  - "8080:5000"
```

### Ollama ne se connecte pas

Vérifiez que l'URL est correcte :
```bash
# Depuis le conteneur, tester la connexion
docker compose exec filamentstock curl http://host.docker.internal:11434

# Si ça ne fonctionne pas, utilisez l'IP de l'hôte
ip addr show docker0  # Linux
# Puis dans .env :
OLLAMA_BASE_URL=http://172.17.0.1:11434
```

### Base de données corrompue

```bash
# Supprimer et recréer (la base sera réinitialisée automatiquement)
docker compose down
rm -rf data/instance/*
docker compose up -d

# Attendre quelques secondes et vérifier les logs
docker compose logs -f filamentstock
```

### Permissions (Linux)

Si vous rencontrez des erreurs de permissions sur les fichiers de données :

```bash
# Méthode 1 : Changer le propriétaire vers l'UID 1000 (utilisateur du conteneur)
sudo chown -R 1000:1000 data/

# Méthode 2 : Donner les permissions d'écriture
chmod -R 755 data/
```

### Erreur "unable to open database file"

Cette erreur survient si le répertoire `data/instance` n'existe pas ou n'a pas les bonnes permissions :

```bash
# 1. Vérifier que les répertoires existent
ls -la data/

# 2. Créer les répertoires si nécessaire
mkdir -p data/instance data/qrcodes data/labels data/uploads

# 3. Corriger les permissions (Linux)
sudo chown -R 1000:1000 data/
# OU
chmod -R 755 data/

# 4. Reconstruire et redémarrer
docker compose down
docker compose up -d --build

# 5. Vérifier les logs
docker compose logs -f
```

**Note :** L'initialisation de la base de données se fait automatiquement au premier démarrage grâce au script `docker-entrypoint.sh`.

### Voir les détails du healthcheck

```bash
docker inspect filamentstock-app | grep -A 10 Health
```

---

## Production

### Recommandations

1. **Utilisez PostgreSQL** au lieu de SQLite
2. **HTTPS** : Mettez un reverse proxy (Nginx, Traefik)
3. **Backups automatiques** : Script cron quotidien
4. **Monitoring** : Ajoutez Prometheus/Grafana
5. **Mises à jour** : Planifiez les mises à jour régulières

### Déploiement avec Nginx

**docker-compose.prod.yml** :
```yaml
version: '3.8'

services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./certs:/etc/nginx/certs:ro
    depends_on:
      - filamentstock
    networks:
      - filamentstock-network

  filamentstock:
    # ... (config existante)
    expose:
      - "5000"  # Pas de ports publics
```

**nginx.conf** :
```nginx
upstream filamentstock {
    server filamentstock:5000;
}

server {
    listen 80;
    server_name filamentstock.example.com;
    
    location / {
        proxy_pass http://filamentstock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Variables d'environnement sensibles

Ne commitez jamais le fichier `.env`. Utilisez Docker Secrets en production :

```yaml
secrets:
  db_password:
    file: ./secrets/db_password.txt
  secret_key:
    file: ./secrets/secret_key.txt

services:
  filamentstock:
    secrets:
      - db_password
      - secret_key
```

---

## 📝 Résumé des commandes

```bash
# Installation
git clone https://github.com/VOTRE_USERNAME/filamentstock.git
cd filamentstock
cp .env.docker.example .env
# Éditez .env

# Démarrage
docker compose up -d
docker compose exec filamentstock python init_db.py

# Mise à jour
git pull
docker compose build --no-cache
docker compose up -d

# Backup
tar -czf backup.tar.gz data/

# Logs
docker compose logs -f

# Arrêt
docker compose down
```

---

**Votre FilamentStock est maintenant prêt en production avec Docker ! 🚀**

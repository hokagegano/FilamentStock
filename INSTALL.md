# 🚀 Guide d'installation détaillé - FilamentStock

Ce guide vous accompagne pas à pas dans l'installation de FilamentStock sur votre système.

---

## 📋 Table des matières

1. [Prérequis système](#prérequis-système)
2. [Installation rapide (recommandée)](#installation-rapide-recommandée)
3. [Installation manuelle détaillée](#installation-manuelle-détaillée)
4. [Configuration](#configuration)
5. [Premier démarrage](#premier-démarrage)
6. [Installation d'Ollama (optionnel)](#installation-dollama-optionnel)
7. [Configuration Home Assistant (optionnel)](#configuration-home-assistant-optionnel)
8. [Déploiement en production](#déploiement-en-production)
9. [Dépannage](#dépannage)

---

## Prérequis système

### Obligatoires

- **Python 3.10 ou supérieur**
  - Vérifiez votre version : `python3 --version` (Linux/Mac) ou `python --version` (Windows)
  - Téléchargement : https://www.python.org/downloads/
  
- **pip** (gestionnaire de paquets Python)
  - Généralement inclus avec Python
  - Vérification : `pip --version`

- **Git** (optionnel, pour cloner le dépôt)
  - Linux : `sudo apt install git` (Ubuntu/Debian) ou `sudo yum install git` (RedHat/CentOS)
  - Mac : `brew install git` ou télécharger depuis https://git-scm.com/
  - Windows : https://git-scm.com/download/win

### Optionnels

- **Ollama** (pour la reconnaissance d'étiquettes par IA)
  - Installation : https://ollama.ai/download
  - Gratuit, fonctionne en local, pas besoin d'internet

- **Home Assistant** (pour intégration imprimantes Bambu Lab)
  - Installation : https://www.home-assistant.io/installation/
  - Nécessite l'intégration Bambu Lab configurée

---

## Installation rapide (recommandée)

### Linux / macOS

```bash
# 1. Cloner le dépôt
git clone https://github.com/VOTRE_USERNAME/filamentstock.git
cd filamentstock

# 2. Lancer le script d'installation automatique
./start.sh
```

Le script va automatiquement :
- Créer un environnement virtuel Python
- Installer toutes les dépendances
- Créer le fichier de configuration `.env`
- Initialiser la base de données avec les données de base
- Lancer l'application

### Windows

```cmd
REM 1. Cloner le dépôt (ou télécharger et décompresser le ZIP)
git clone https://github.com/VOTRE_USERNAME/filamentstock.git
cd filamentstock

REM 2. Double-cliquer sur start.bat
REM ou lancer depuis la ligne de commande :
start.bat
```

---

## Installation manuelle détaillée

### Étape 1 : Télécharger le projet

**Option A - Avec Git :**
```bash
git clone https://github.com/VOTRE_USERNAME/filamentstock.git
cd filamentstock
```

**Option B - Sans Git :**
1. Téléchargez le ZIP depuis GitHub
2. Décompressez l'archive
3. Ouvrez un terminal dans le dossier décompressé

### Étape 2 : Créer un environnement virtuel

**Linux / macOS :**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (CMD) :**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**Windows (PowerShell) :**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

> 💡 **Astuce** : Vous devriez voir `(venv)` apparaître au début de votre ligne de commande.

### Étape 3 : Mettre à jour pip

```bash
pip install --upgrade pip
```

### Étape 4 : Installer les dépendances

**Installation standard :**
```bash
pip install -r requirements.txt
```

**Installation complète (avec outils de développement) :**
```bash
pip install -r requirements-dev.txt
```

> ⚠️ **Note** : L'installation peut prendre quelques minutes selon votre connexion.

### Étape 5 : Configuration

Copiez le fichier d'exemple :
```bash
cp .env.example .env
```

Générez une clé secrète forte :
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Éditez `.env` et remplacez `SECRET_KEY` par la clé générée :
```env
SECRET_KEY=votre-cle-generee-ici
```

### Étape 6 : Initialiser la base de données

```bash
python init_db.py
```

Vous devriez voir :
```
🗄️  Création des tables...
✅ Tables créées avec succès
🎨 Ajout des couleurs de base...
✅ 20 couleurs ajoutées
📦 Ajout des types de filaments...
✅ 10 types de filaments ajoutés
🏷️  Ajout des marques de base...
✅ 8 marques ajoutées
✨ Base de données initialisée avec succès !
```

### Étape 7 : Lancer l'application

```bash
python run.py
```

Ouvrez votre navigateur sur : **http://localhost:5000**

---

## Configuration

### Configuration de base

Le fichier `.env` contient toutes les configurations :

```env
# Mode (development ou production)
FLASK_ENV=development

# Clé secrète (OBLIGATOIRE - à changer)
SECRET_KEY=votre-cle-secrete-unique

# Base de données
DATABASE_URL=sqlite:///instance/filamentstock.db

# Serveur
APP_HOST=0.0.0.0
APP_PORT=5000
```

### Changer le port

Si le port 5000 est déjà utilisé :
```env
APP_PORT=8080
```

### Utiliser PostgreSQL

1. Installez PostgreSQL et créez une base de données
2. Installez le driver Python :
   ```bash
   pip install psycopg2-binary
   ```
3. Modifiez `.env` :
   ```env
   DATABASE_URL=postgresql://username:password@localhost/filamentstock
   ```

---

## Premier démarrage

### 1. Accéder à l'application

Ouvrez : http://localhost:5000

### 2. Créer votre première bobine

1. Cliquez sur **"Nouvelle bobine"**
2. Sélectionnez une marque (ex: Bambu Lab)
3. Choisissez un type (ex: PLA)
4. Sélectionnez une couleur (ex: Blanc)
5. Indiquez le diamètre (1.75mm)
6. Renseignez les poids (initial et actuel en grammes)
7. Cliquez sur **"Créer"**

Un QR code est automatiquement généré !

### 3. Explorer le Dashboard

Accédez au **Dashboard** pour voir :
- Statistiques globales
- Visualisation des couleurs
- Graphiques par marque/type
- Alertes stock bas

---

## Installation d'Ollama (optionnel)

Ollama permet de scanner automatiquement les étiquettes de filaments avec l'IA.

### 1. Installer Ollama

**Linux :**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**macOS :**
```bash
brew install ollama
```

**Windows :**
Téléchargez l'installateur : https://ollama.ai/download/windows

### 2. Télécharger un modèle vision

**Recommandé (meilleure qualité) :**
```bash
ollama pull llama3.2-vision:11b
```

**Alternatif (plus rapide) :**
```bash
ollama pull qwen3-vl:2b
```

### 3. Configurer FilamentStock

Dans `.env` :
```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2-vision:11b
```

### 4. Tester

1. Allez sur **Scanner** dans FilamentStock
2. Uploadez une photo d'étiquette de filament
3. L'IA extrait automatiquement les informations
4. Vérifiez et validez

---

## Configuration Home Assistant (optionnel)

Pour synchroniser automatiquement avec vos imprimantes Bambu Lab.

### 1. Installer l'intégration Bambu Lab dans Home Assistant

Suivez le guide : https://www.home-assistant.io/integrations/bambulab/

### 2. Créer un token d'accès longue durée

1. Dans Home Assistant, allez dans votre profil
2. En bas, section **"Tokens d'accès longue durée"**
3. Cliquez sur **"Créer un token"**
4. Donnez un nom : "FilamentStock"
5. Copiez le token généré

### 3. Configurer FilamentStock

Dans `.env` :
```env
HOME_ASSISTANT_URL=http://192.168.1.100:8123
HOME_ASSISTANT_TOKEN=votre-token-longue-duree
```

### 4. Configurer vos imprimantes

1. Dans FilamentStock, allez dans **"Imprimantes"**
2. Cliquez sur **"Nouvelle imprimante"**
3. Renseignez le nom et l'ID de l'imprimante dans Home Assistant
4. Créez les AMS associés

La synchronisation se lance automatiquement toutes les 10 minutes !

---

## Déploiement en production

### Avec Gunicorn (recommandé)

```bash
# Installer Gunicorn (déjà dans requirements.txt)
pip install gunicorn

# Lancer avec 4 workers
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

### Avec systemd (Linux)

Créez `/etc/systemd/system/filamentstock.service` :

```ini
[Unit]
Description=FilamentStock Application
After=network.target

[Service]
User=votre-utilisateur
WorkingDirectory=/chemin/vers/filamentstock
Environment="PATH=/chemin/vers/filamentstock/venv/bin"
ExecStart=/chemin/vers/filamentstock/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 run:app

[Install]
WantedBy=multi-user.target
```

Activez et démarrez :
```bash
sudo systemctl enable filamentstock
sudo systemctl start filamentstock
```

### Avec Nginx (reverse proxy)

Configuration Nginx :
```nginx
server {
    listen 80;
    server_name filamentstock.votredomaine.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### HTTPS avec Let's Encrypt

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d filamentstock.votredomaine.com
```

---

## Dépannage

### Problème : "ModuleNotFoundError"

**Solution :**
```bash
# Vérifiez que l'environnement virtuel est activé
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Réinstallez les dépendances
pip install -r requirements.txt
```

### Problème : "Port 5000 already in use"

**Solution :**
Changez le port dans `.env` :
```env
APP_PORT=8080
```

### Problème : Ollama ne répond pas

**Solution :**
```bash
# Vérifiez qu'Ollama est lancé
ollama serve

# Testez le modèle
ollama run llama3.2-vision:11b

# Vérifiez l'URL dans .env
OLLAMA_BASE_URL=http://localhost:11434
```

### Problème : Erreur de base de données

**Solution :**
```bash
# Supprimez la base et réinitialisez
rm -rf instance/
python init_db.py
```

### Problème : Permissions sur Linux

**Solution :**
```bash
# Rendez les scripts exécutables
chmod +x start.sh
chmod +x init_db.py
```

### Besoin d'aide ?

- 📖 Consultez le README.md
- 🐛 Ouvrez une issue sur GitHub
- 💬 Consultez les discussions

---

**Félicitations ! Vous êtes prêt à gérer votre stock de filaments ! 🎉**

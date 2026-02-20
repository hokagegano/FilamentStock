# 🎯 Démarrage rapide - FilamentStock

**Choisissez votre méthode d'installation préférée**

---

## 🐳 Option 1 : Docker (RECOMMANDÉ - Le plus simple !)

### ✅ Avantages
- Installation en 4 commandes
- Pas besoin de Python
- Isolé et portable
- Facile à mettre à jour

### 📦 Installation

**Méthode 1 : Script automatique (recommandé)**
```bash
# 1. Cloner
git clone https://github.com/VOTRE_USERNAME/filamentstock.git
cd filamentstock

# 2. Lancer le script
./start-docker.sh

# ✨ Terminé !
# Accédez à http://localhost:5000
```

**Méthode 2 : Manuelle**
```bash
# 1. Cloner
git clone https://github.com/VOTRE_USERNAME/filamentstock.git
cd filamentstock

# 2. Configurer (générez une clé secrète)
cp .env.docker.example .env
openssl rand -hex 32  # Copiez le résultat dans .env

# 3. Créer les répertoires
mkdir -p data/instance data/qrcodes data/labels data/uploads

# 4. Lancer (initialisation automatique de la base de données)
docker compose up -d

# ✨ Terminé !
# Accédez à http://localhost:5000
```

### 📚 Documentation complète
**➡️ [Guide Docker](DOCKER.md)**

---

## 🐍 Option 2 : Installation Python classique

### ✅ Avantages
- Contrôle total
- Idéal pour développement
- Pas besoin de Docker

### 📦 Installation

```bash
# 1. Cloner
git clone https://github.com/VOTRE_USERNAME/filamentstock.git
cd filamentstock

# 2. Environnement virtuel
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou venv\Scripts\activate (Windows)

# 3. Installer
pip install -r requirements.txt

# 4. Configurer
cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
# Copiez le résultat dans .env

# 5. Initialiser
python init_db.py

# 6. Lancer
python run.py

# ✨ Terminé !
# Accédez à http://localhost:5000
```

### 📚 Documentation complète
**➡️ [Guide d'installation](INSTALL.md)**

---

## 🚀 Option 3 : Script automatique (Linux/Mac seulement)

```bash
git clone https://github.com/VOTRE_USERNAME/filamentstock.git
cd filamentstock
./start.sh
```

Le script fait tout automatiquement !

---

## ❓ Quelle option choisir ?

| Critère | Docker 🐳 | Python 🐍 | Script 🚀 |
|---------|-----------|-----------|-----------|
| **Simplicité** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Production** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ |
| **Développement** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **Mise à jour** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| **Isolation** | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐ |
| **Windows** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ❌ |

### 💡 Nos recommandations

- **Débutant / Usage simple** → 🐳 **Docker** ou 🚀 **Script**
- **Développeur** → 🐍 **Python**
- **Production / Serveur** → 🐳 **Docker**

---

## 📖 Documentation complète

- **[README.md](README.md)** - Présentation générale
- **[DOCKER.md](DOCKER.md)** - Guide Docker complet
- **[INSTALL.md](INSTALL.md)** - Installation manuelle détaillée
- **[ABOUT.md](ABOUT.md)** - À propos du projet
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - Contribuer au projet

---

## 🆘 Besoin d'aide ?

### Problèmes courants

**Port 5000 déjà utilisé**
```bash
# Docker : éditez docker-compose.yml
ports:
  - "8080:5000"

# Python : éditez .env
APP_PORT=8080
```

**Erreur de permissions (Linux)**
```bash
sudo chown -R $USER:$USER .
chmod +x start.sh
```

**Docker ne démarre pas**
```bash
docker compose logs
```

### Support

- 🐛 [Issues GitHub](../../issues)
- 💬 [Discussions](../../discussions)
- 📖 Documentation dans le dépôt

---

## 🎉 Prêt à démarrer !

Une fois installé :

1. **Créez votre première bobine** 
   - Allez dans "Nouvelle bobine"
   - Remplissez les informations
   - Un QR code est généré automatiquement

2. **Explorez le Dashboard**
   - Statistiques en temps réel
   - Visualisation des couleurs
   - Graphiques interactifs

3. **Scannez des étiquettes** (avec Ollama)
   - Installez Ollama (optionnel)
   - Allez dans "Scanner"
   - Uploadez une photo d'étiquette
   - L'IA extrait les données automatiquement

4. **Synchronisez vos imprimantes** (avec Home Assistant)
   - Configurez Home Assistant
   - Ajoutez vos imprimantes
   - Synchronisation automatique toutes les 10 min

---

**Bon stockage de filaments ! 📦✨**

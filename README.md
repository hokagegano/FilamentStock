# 📦 FilamentStock

**Système de gestion intelligent de stock de filaments pour imprimantes 3D**

FilamentStock est une application web Flask qui vous permet de gérer votre stock de filaments d'impression 3D avec des fonctionnalités avancées :
- 🎨 Visualisation des couleurs par type de matériau
- 📱 Scan d'étiquettes avec reconnaissance IA (Ollama)
- 🔄 Synchronisation automatique avec les imprimantes Bambu Lab (AMS)
- 📊 Tableaux de bord et statistiques détaillées
- 🏷️ Génération automatique de QR codes
- ⚠️ Alertes de stock bas

---

## 🚀 Installation rapide

### 🐳 Avec Docker (RECOMMANDÉ)

**La méthode la plus simple !**

```bash
# 1. Cloner le projet
git clone https://github.com/VOTRE_USERNAME/filamentstock.git
cd filamentstock

# 2. Configurer
cp .env.docker.example .env
# Éditez .env et changez SECRET_KEY

# 3. Lancer (l'initialisation de la base est automatique)
docker compose up -d

# 4. Accéder à http://localhost:5000
```

**➡️ [Guide Docker complet](DOCKER.md)**

---

### 📦 Installation manuelle (Python)

### Prérequis

- **Python 3.10+** installé sur votre système
- **Git** (optionnel, pour cloner le dépôt)
- **Ollama** (optionnel, pour la reconnaissance d'étiquettes par IA)
- **Home Assistant** (optionnel, pour l'intégration Bambu Lab)

### 1️⃣ Cloner le projet

```bash
git clone https://github.com/VOTRE_USERNAME/filamentstock.git
cd filamentstock
```

Ou téléchargez et décompressez l'archive ZIP.

### 2️⃣ Créer un environnement virtuel

**Linux / macOS :**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows :**
```cmd
python -m venv venv
venv\Scripts\activate
```

### 3️⃣ Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4️⃣ Configuration

Copiez le fichier d'exemple de configuration :

```bash
cp .env.example .env
```

Éditez le fichier `.env` avec vos paramètres :

```env
# Configuration Flask
FLASK_ENV=development
SECRET_KEY=votre-cle-secrete-aleatoire-ici

# Base de données (SQLite par défaut)
DATABASE_URL=sqlite:///instance/filamentstock.db

# Ollama (pour reconnaissance d'étiquettes - optionnel)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2-vision:11b

# Home Assistant (pour intégration Bambu Lab - optionnel)
HOME_ASSISTANT_URL=http://votre-home-assistant:8123
HOME_ASSISTANT_TOKEN=votre-token-longue-duree

# Application
APP_HOST=0.0.0.0
APP_PORT=5000
```

**Note importante :** Générez une clé secrète forte avec :
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 5️⃣ Initialiser la base de données

Lancez le script d'initialisation qui va créer les tables et ajouter les données de base (couleurs, types de filaments, marques) :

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

### 6️⃣ Lancer l'application

```bash
python run.py
```

L'application sera accessible sur : **http://localhost:5000**

---

## 📖 Guide d'utilisation

### Ajouter une bobine manuellement

1. Cliquez sur **"Nouvelle bobine"** dans le menu
2. Remplissez les informations :
   - Marque (ou créez-en une nouvelle)
   - Type de filament (PLA, PETG, ABS, etc.)
   - Couleur
   - Diamètre (1.75mm ou 2.85mm)
   - Poids initial et actuel
   - Prix d'achat (optionnel)
3. Cliquez sur **"Créer"**
4. Un QR code est automatiquement généré

### Scanner une étiquette (nécessite Ollama)

1. Installez Ollama : https://ollama.ai
2. Téléchargez le modèle vision :
   ```bash
   ollama pull llama3.2-vision:11b
   ```
3. Dans FilamentStock, allez sur **"Scanner"**
4. Prenez une photo de l'étiquette du filament ou uploadez une image
5. L'IA extrait automatiquement les informations
6. Vérifiez et validez les données
7. La bobine est créée avec un QR code

### Intégration Bambu Lab AMS

Si vous avez une imprimante Bambu Lab avec AMS (Automatic Material System) :

1. Configurez l'intégration Bambu Lab dans Home Assistant
2. Ajoutez vos identifiants Home Assistant dans `.env`
3. Créez vos imprimantes dans FilamentStock (Menu → Imprimantes)
4. Créez les AMS associés à chaque imprimante
5. La synchronisation automatique se lance toutes les 5 minutes
6. Les bobines sont automatiquement détectées et créées

**Voir le guide détaillé :** `BAMBULAB_AMS_INTEGRATION.md` (si disponible)

---

## 🎨 Fonctionnalités principales

### Dashboard

- **Statistiques globales** : Nombre de bobines, valeur totale, poids disponible
- **Visualisation des couleurs par matériau** : Cercles colorés avec compteur (x2, x3...) ou pourcentage restant
- **Graphiques** : Répartition par marque et type de filament
- **Alertes stock bas** : Liste des bobines à réapprovisionner

### Gestion des bobines

- Création manuelle ou par scan d'étiquette
- Modification du poids restant
- Historique d'utilisation par projet
- Génération de QR codes uniques
- Emplacements de stockage

### Recherche et filtres

- Recherche par marque, type, couleur
- Filtres multiples
- Tri par date, poids, prix

---

## 🔧 Configuration avancée

### 🐳 Déploiement Docker

FilamentStock inclut une configuration Docker complète pour un déploiement facile.

**Voir le guide complet : [DOCKER.md](DOCKER.md)**

Options disponibles :
- **SQLite** (simple, par défaut)
- **PostgreSQL** (recommandé pour production)
- Configuration avec Nginx et HTTPS
- Backups automatiques

### Utiliser PostgreSQL ou MySQL

Modifiez `DATABASE_URL` dans `.env` :

**PostgreSQL :**
```env
DATABASE_URL=postgresql://user:password@localhost/filamentstock
```

**MySQL :**
```env
DATABASE_URL=mysql+pymysql://user:password@localhost/filamentstock
```

Installez le driver correspondant :
```bash
pip install psycopg2-binary  # PostgreSQL
# ou
pip install pymysql  # MySQL
```

### Déploiement en production

1. **Changez `FLASK_ENV` en production** dans `.env`
2. **Utilisez un serveur WSGI** comme Gunicorn :
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 run:app
   ```
3. **Configurez un reverse proxy** (Nginx, Apache)
4. **Activez HTTPS** avec Let's Encrypt

### Sauvegardes

**Base de données SQLite :**
```bash
cp instance/filamentstock.db instance/filamentstock.db.backup
```

**Exporter les données :**
```bash
sqlite3 instance/filamentstock.db .dump > backup.sql
```

---

## 🛠️ Développement

### Structure du projet

```
filamentstock/
├── app/
│   ├── __init__.py          # Factory Flask
│   ├── models/              # Modèles de données
│   ├── routes/              # Routes et blueprints
│   ├── services/            # Services (Ollama, QR, HomeAssistant)
│   ├── templates/           # Templates Jinja2
│   └── static/              # CSS, JS, images
├── migrations/              # Migrations Alembic
├── tests/                   # Tests unitaires
├── config.py                # Configuration
├── run.py                   # Point d'entrée
├── init_db.py               # Initialisation DB
└── requirements.txt         # Dépendances
```

### Lancer les tests

```bash
pytest
```

### Créer une migration

Après modification des modèles :
```bash
flask db migrate -m "Description du changement"
flask db upgrade
```

---

## 🐛 Dépannage

### Erreur "ModuleNotFoundError"

Vérifiez que l'environnement virtuel est activé :
```bash
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

### L'IA ne détecte pas les étiquettes

- Vérifiez qu'Ollama est lancé : `ollama serve`
- Testez le modèle : `ollama run llama3.2-vision:11b`
- Vérifiez `OLLAMA_BASE_URL` dans `.env`

### La synchronisation AMS ne fonctionne pas

- Vérifiez Home Assistant est accessible
- Testez le token : `curl -H "Authorization: Bearer VOTRE_TOKEN" http://votre-ha:8123/api/`
- Consultez les logs : `tail -f app.log`

### Port 5000 déjà utilisé

Changez le port dans `.env` :
```env
APP_PORT=5001
```

---

## 📝 Licence

MIT License - Vous êtes libre d'utiliser, modifier et distribuer ce projet.

---

## 🤝 Contribution

Les contributions sont les bienvenues ! 

1. Forkez le projet
2. Créez une branche feature (`git checkout -b feature/AmazingFeature`)
3. Committez vos changements (`git commit -m 'Add AmazingFeature'`)
4. Pushez sur la branche (`git push origin feature/AmazingFeature`)
5. Ouvrez une Pull Request

---

## 📧 Support

Pour toute question ou problème :
- Ouvrez une issue sur GitHub
- Consultez la documentation dans le dossier du projet

---

## 🙏 Remerciements

- **Flask** - Framework web
- **Ollama** - IA locale pour reconnaissance d'images
- **Home Assistant** - Domotique open source
- **Bambu Lab** - Imprimantes 3D innovantes
- **TailwindCSS** - Framework CSS

---

**Bon stockage de filaments ! 🎉**

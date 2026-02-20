# 📁 Structure du projet FilamentStock

```
filamentstock/
├── 📄 README.md                    # Guide principal et présentation
├── 📄 INSTALL.md                   # Guide d'installation détaillé
├── 📄 ABOUT.md                     # À propos du projet
├── 📄 CHANGELOG.md                 # Historique des versions
├── 📄 LICENSE                      # Licence MIT
├── 📄 .gitignore                   # Fichiers à ignorer par Git
├── 📄 .env.example                 # Configuration exemple
│
├── 🚀 start.sh                     # Script de démarrage Linux/Mac
├── 🚀 start.bat                    # Script de démarrage Windows
├── 🚀 run.py                       # Point d'entrée de l'application
├── 🚀 init_db.py                   # Script d'initialisation de la base de données
├── 📄 config.py                    # Configuration de l'application
│
├── 📦 requirements.txt             # Dépendances Python essentielles
├── 📦 requirements-dev.txt         # Dépendances de développement
│
├── 📁 app/                         # Application principale
│   ├── __init__.py                 # Factory Flask
│   │
│   ├── 📁 models/                  # Modèles de données (SQLAlchemy)
│   │   ├── __init__.py
│   │   ├── brand.py                # Marques de filaments
│   │   ├── color.py                # Couleurs
│   │   ├── filament_type.py        # Types de filaments (PLA, PETG, etc.)
│   │   ├── spool.py                # Bobines de filament
│   │   ├── usage_history.py        # Historique d'utilisation
│   │   ├── vision_feedback.py      # Retours sur le scan IA
│   │   ├── printer.py              # Imprimantes 3D
│   │   ├── ams.py                  # Systèmes AMS
│   │   ├── ams_slot.py             # Emplacements AMS
│   │   └── ams_history.py          # Historique AMS
│   │
│   ├── 📁 routes/                  # Routes et contrôleurs (Blueprints)
│   │   ├── __init__.py
│   │   ├── web.py                  # Routes web principales
│   │   ├── api.py                  # API REST
│   │   ├── vision.py               # Scanner IA
│   │   └── ams.py                  # Routes AMS/Imprimantes
│   │
│   ├── 📁 services/                # Couche service (logique métier)
│   │   ├── __init__.py
│   │   ├── ollama_service.py       # Service IA Ollama
│   │   ├── qrcode_service.py       # Génération de QR codes
│   │   ├── homeassistant_service.py # Intégration Home Assistant
│   │   └── export_service.py       # Export de données
│   │
│   ├── 📁 templates/               # Templates HTML (Jinja2)
│   │   ├── base.html               # Template de base
│   │   ├── index.html              # Page d'accueil
│   │   ├── dashboard.html          # Tableau de bord
│   │   │
│   │   ├── 📁 components/          # Composants réutilisables
│   │   │   ├── navbar.html
│   │   │   ├── alert.html
│   │   │   └── modal.html
│   │   │
│   │   ├── 📁 spools/              # Pages gestion bobines
│   │   │   ├── list.html           # Liste des bobines
│   │   │   ├── detail.html         # Détail d'une bobine
│   │   │   └── form.html           # Formulaire création/édition
│   │   │
│   │   ├── 📁 vision/              # Pages scanner IA
│   │   │   ├── scanner.html        # Interface de scan
│   │   │   └── history.html        # Historique des scans
│   │   │
│   │   ├── 📁 ams/                 # Pages AMS/Imprimantes
│   │   │   ├── printers.html       # Liste des imprimantes
│   │   │   ├── printer_detail.html # Détail imprimante
│   │   │   ├── printer_form.html   # Formulaire imprimante
│   │   │   ├── overview.html       # Vue d'ensemble AMS
│   │   │   └── history.html        # Historique AMS
│   │   │
│   │   ├── 📁 catalog/             # Pages catalogue
│   │   │   └── index.html          # Catalogue couleurs/types
│   │   │
│   │   └── 📁 alerts/              # Pages alertes
│   │       └── low_stock.html      # Alertes stock bas
│   │
│   ├── 📁 static/                  # Fichiers statiques
│   │   ├── 📁 css/
│   │   │   └── custom.css          # Styles personnalisés
│   │   ├── 📁 js/
│   │   │   └── utils.js            # Fonctions JavaScript
│   │   ├── 📁 qrcodes/             # QR codes générés
│   │   │   └── .gitkeep
│   │   ├── 📁 labels/              # Photos d'étiquettes
│   │   │   └── .gitkeep
│   │   └── 📁 uploads/             # Uploads temporaires
│   │       └── .gitkeep
│   │
│   ├── 📁 utils/                   # Fonctions utilitaires
│   │   ├── __init__.py
│   │   └── helpers.py              # Fonctions d'aide
│   │
│   └── scheduler.py                # Tâches planifiées (APScheduler)
│
├── 📁 migrations/                  # Migrations de base de données (Alembic)
│   ├── README
│   ├── alembic.ini
│   ├── env.py
│   ├── script.py.mako
│   └── 📁 versions/                # Versions de migrations
│       ├── 8cdbbe51b6b1_initial_migration.py
│       └── e9a536255270_add_ams_support.py
│
├── 📁 tests/                       # Tests unitaires (pytest)
│   └── (à développer)
│
└── 📁 instance/                    # Données locales (créé automatiquement)
    └── filamentstock.db            # Base de données SQLite

```

## 📊 Statistiques

- **Fichiers Python** : ~30 fichiers
- **Templates HTML** : ~20 templates
- **Modèles de données** : 10 modèles
- **Services** : 4 services principaux
- **Routes** : 4 blueprints

## 🎨 Technologies

### Backend
- **Flask 3.0** - Framework web
- **SQLAlchemy** - ORM
- **Alembic** - Migrations DB
- **APScheduler** - Tâches planifiées
- **Pillow** - Traitement d'images
- **Requests** - Client HTTP

### Frontend
- **Jinja2** - Templates
- **TailwindCSS** - Framework CSS
- **Chart.js** - Graphiques
- **Vanilla JS** - JavaScript natif

### Intégrations
- **Ollama** - IA locale
- **Home Assistant** - Domotique
- **QRCode** - Génération codes-barres

## 📝 Fichiers de configuration

### `.env` (à créer depuis `.env.example`)
Configuration de l'application :
- Variables Flask (SECRET_KEY, FLASK_ENV)
- Configuration base de données
- Paramètres Ollama
- Credentials Home Assistant
- Paramètres serveur

### `config.py`
Classes de configuration par environnement :
- `DevelopmentConfig` - Développement
- `ProductionConfig` - Production
- `TestingConfig` - Tests

## 🗄️ Base de données

### Tables principales
- **brands** - Marques de filaments
- **colors** - Couleurs disponibles
- **filament_types** - Types de filaments
- **spools** - Bobines en stock
- **usage_history** - Historique d'utilisation
- **vision_feedback** - Retours sur scans IA
- **printers** - Imprimantes 3D
- **ams** - Systèmes AMS
- **ams_slots** - Emplacements AMS
- **ams_history** - Historique synchronisation AMS

## 🚀 Points d'entrée

### Pour l'utilisateur final
- `start.sh` (Linux/Mac) ou `start.bat` (Windows)

### Pour le développement
- `run.py` - Lance le serveur Flask
- `init_db.py` - Initialise la base de données

### Pour les tests
- `pytest` - Lance les tests unitaires

## 📦 Dépendances

### Essentielles (requirements.txt)
- Flask, SQLAlchemy, Pillow, Requests
- QRCode, APScheduler, python-dotenv
- Gunicorn (production)

### Développement (requirements-dev.txt)
- Pandas, openpyxl (export données)
- pytest, coverage (tests)
- black, flake8, pylint (qualité code)
- sphinx (documentation)

---

Pour plus de détails, consultez :
- **Installation** : `INSTALL.md`
- **Utilisation** : `README.md`
- **À propos** : `ABOUT.md`

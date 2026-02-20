# Changelog

Toutes les modifications notables de ce projet seront documentées dans ce fichier.

Le format est basé sur [Keep a Changelog](https://keepachangelog.com/fr/1.0.0/),
et ce projet adhère au [Semantic Versioning](https://semver.org/lang/fr/).

## [1.0.0] - 2025-02-19

### Ajouté
- 🎨 Visualisation des couleurs par matériau dans le dashboard
  - Affichage en cercles colorés
  - Compteur de bobines (x2, x3, etc.) pour les couleurs multiples
  - Pourcentage restant pour les bobines uniques non pleines
  - Contraste automatique du texte (blanc/noir) selon la couleur de fond
- 🔄 Redirection automatique vers la page scanner après création de bobine
- 📦 Gestion complète des bobines de filament
- 📊 Dashboard avec statistiques et graphiques
- 🏷️ Génération automatique de QR codes pour chaque bobine
- 📱 Scanner d'étiquettes avec reconnaissance IA via Ollama
- 🔄 Synchronisation automatique avec imprimantes Bambu Lab (AMS) via Home Assistant
- ⚠️ Alertes de stock bas configurables
- 📝 Historique d'utilisation par projet
- 🔍 Recherche et filtres avancés
- 🌐 Interface web responsive (TailwindCSS)
- 🗃️ Support SQLite, PostgreSQL, MySQL

### Technique
- Architecture Flask avec blueprints modulaires
- Modèles SQLAlchemy avec migrations Alembic
- Services découplés (Ollama, QR Code, Home Assistant)
- Scheduler APScheduler pour tâches automatiques
- Templates Jinja2 avec filtres personnalisés
- API REST pour intégrations externes

### Documentation
- README complet avec guide d'installation
- Script d'initialisation de base de données
- Fichiers de configuration exemple
- Scripts de démarrage pour Linux/Windows
- Documentation des modèles de données

## [À venir]

### Prévu pour v1.1.0
- Export/Import de données (CSV, JSON)
- Support multi-utilisateurs avec authentification
- Application mobile (Flutter/React Native)
- Notifications push pour alertes stock
- Intégration avec d'autres slicers (PrusaSlicer, Cura)
- Prédiction de consommation basée sur l'historique
- Support d'autres systèmes AMS (Prusa, etc.)

---

Pour les détails de chaque commit, consultez l'historique Git.

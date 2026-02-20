# 📦 À propos de FilamentStock

FilamentStock est un système de gestion de stock intelligent conçu spécifiquement pour les passionnés et professionnels de l'impression 3D.

## 🎯 Objectif

Gérer efficacement votre stock de filaments avec :
- Suivi précis des quantités disponibles
- Organisation par marque, type et couleur
- Alertes de stock bas automatiques
- Intégration avec vos imprimantes 3D
- Reconnaissance automatique d'étiquettes par IA

## ✨ Points forts

### 🚀 Facile à installer
- Script d'installation automatique
- Base de données SQLite intégrée (pas de serveur DB à configurer)
- Fonctionne immédiatement après installation

### 🎨 Interface moderne
- Design responsive (ordinateur, tablette, mobile)
- Visualisation intuitive des couleurs
- Tableaux de bord interactifs avec graphiques

### 🤖 Intelligence artificielle locale
- Reconnaissance d'étiquettes avec Ollama
- Aucune donnée envoyée sur internet
- Fonctionne 100% en local

### 🔄 Synchronisation automatique
- Intégration Bambu Lab AMS via Home Assistant
- Détection automatique des nouvelles bobines
- Mise à jour en temps réel

### 📊 Suivi détaillé
- Historique d'utilisation par projet
- Statistiques de consommation
- Calcul automatique de la valeur du stock
- Export de données

## 🏗️ Architecture technique

### Backend
- **Flask 3.0** - Framework web Python moderne et léger
- **SQLAlchemy** - ORM puissant pour la gestion de base de données
- **APScheduler** - Tâches automatiques et synchronisation
- **Pillow** - Traitement d'images pour QR codes et labels

### Frontend
- **Jinja2** - Templates HTML dynamiques
- **TailwindCSS** - Framework CSS utility-first
- **Chart.js** - Graphiques interactifs
- **Vanilla JS** - JavaScript sans framework lourd

### Intégrations
- **Ollama** - IA locale pour vision et reconnaissance
- **Home Assistant** - Domotique et intégration IoT
- **QR Code** - Génération automatique de codes-barres

## 📈 Évolution du projet

### Version actuelle : 1.0.0

- ✅ Gestion complète des bobines
- ✅ Scanner d'étiquettes IA
- ✅ Intégration Bambu Lab AMS
- ✅ Dashboard et statistiques
- ✅ QR codes automatiques
- ✅ Alertes stock bas

### Roadmap

#### v1.1 (à venir)
- Export/Import CSV et Excel
- Recherche avancée avec filtres
- Gestion multi-utilisateurs
- Mode sombre

#### v1.2
- Application mobile (Flutter)
- Notifications push
- Scan de QR codes avec smartphone
- Intégration slicers (PrusaSlicer, Cura)

#### v2.0
- Prédictions de consommation par IA
- Suggestions de réapprovisionnement
- Intégration e-commerce (achat direct)
- Support d'autres marques d'imprimantes (Prusa, Creality, etc.)
- API publique pour développeurs

## 🤝 Contribuer

FilamentStock est un projet open source. Les contributions sont les bienvenues !

### Comment contribuer

1. **Signaler des bugs** : Ouvrez une issue sur GitHub
2. **Proposer des fonctionnalités** : Créez une discussion
3. **Améliorer le code** : Fork → Branch → Pull Request
4. **Traduire** : Aidez à traduire l'interface
5. **Documenter** : Améliorez la documentation

### Guidelines

- Code Python : Suivre PEP 8
- Tests : Ajouter des tests unitaires pour les nouvelles fonctionnalités
- Documentation : Commenter le code complexe
- Commits : Messages clairs et descriptifs en français

## 📜 Licence

MIT License - Libre d'utilisation, modification et distribution.

Voir le fichier [LICENSE](LICENSE) pour plus de détails.

## 🙏 Remerciements

### Technologies utilisées
- Flask et l'écosystème Python
- Ollama pour l'IA locale
- Home Assistant pour la domotique
- TailwindCSS pour le design
- La communauté open source

### Inspirations
- Printables.com pour les exemples de gestion de stock
- Bambu Lab pour l'innovation en impression 3D
- La communauté Reddit r/3Dprinting

## 📞 Contact et support

- 🐛 **Bugs** : Ouvrez une issue sur GitHub
- 💡 **Suggestions** : Créez une discussion
- 📖 **Documentation** : Consultez INSTALL.md et README.md
- 🌐 **Site web** : [À venir]

## 🌟 Statistiques du projet

- Langage principal : Python 🐍
- Framework : Flask
- Lignes de code : ~5000+
- Fichiers : 50+
- Tests : En développement

## 🎖️ Badges

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/flask-3.0-green.svg)](https://flask.palletsprojects.com/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

---

**Développé avec ❤️ pour la communauté de l'impression 3D**

*Dernière mise à jour : Février 2025*

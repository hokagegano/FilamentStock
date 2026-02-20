#!/bin/bash

# Script de démarrage rapide pour FilamentStock
# Ce script configure et lance l'application en mode développement

echo "🚀 Démarrage de FilamentStock..."
echo ""

# Vérifier si Python est installé
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 n'est pas installé. Veuillez l'installer d'abord."
    exit 1
fi

echo "✅ Python 3 détecté"

# Vérifier si l'environnement virtuel existe
if [ ! -d "venv" ]; then
    echo "📦 Création de l'environnement virtuel..."
    python3 -m venv venv
    echo "✅ Environnement virtuel créé"
fi

# Activer l'environnement virtuel
echo "🔧 Activation de l'environnement virtuel..."
source venv/bin/activate

# Installer les dépendances
echo "📥 Installation des dépendances..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo "✅ Dépendances installées"

# Vérifier si le fichier .env existe
if [ ! -f ".env" ]; then
    echo "⚙️  Création du fichier .env..."
    cp .env.example .env
    echo "⚠️  ATTENTION: Pensez à modifier le fichier .env avec vos paramètres !"
    echo ""
fi

# Vérifier si la base de données existe
if [ ! -f "instance/filamentstock.db" ]; then
    echo "🗄️  Initialisation de la base de données..."
    python init_db.py
    echo ""
fi

# Lancer l'application
echo "🎉 Lancement de FilamentStock..."
echo "📍 L'application sera accessible sur : http://localhost:5000"
echo ""
echo "Pour arrêter l'application, appuyez sur Ctrl+C"
echo ""

python run.py

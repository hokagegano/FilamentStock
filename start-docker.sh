#!/bin/bash

# Script de démarrage Docker pour FilamentStock
# Ce script prépare l'environnement et lance l'application

set -e  # Arrêter en cas d'erreur

echo "🚀 Démarrage de FilamentStock avec Docker..."
echo ""

# Vérifier que Docker est installé
if ! command -v docker &> /dev/null; then
    echo "❌ Docker n'est pas installé."
    echo "Installez Docker : https://docs.docker.com/get-docker/"
    exit 1
fi

# Vérifier que Docker Compose est installé
if ! command -v docker compose &> /dev/null && ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose n'est pas installé."
    echo "Installez Docker Compose : https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker détecté"

# Créer les répertoires de données nécessaires
echo "📁 Création des répertoires de données..."
mkdir -p data/instance
mkdir -p data/qrcodes
mkdir -p data/labels
mkdir -p data/uploads

# Donner les bonnes permissions (propriétaire UID 1000 comme dans le Dockerfile)
if [ "$(id -u)" = "0" ]; then
    # Si exécuté en root, changer le propriétaire
    chown -R 1000:1000 data/
else
    # Sinon, s'assurer que l'utilisateur courant a les droits
    chmod -R 755 data/
fi

echo "✅ Répertoires créés"

# Vérifier si le fichier .env existe
if [ ! -f ".env" ]; then
    echo "⚠️  Le fichier .env n'existe pas."
    echo "📝 Création depuis .env.docker.example..."
    cp .env.docker.example .env
    
    echo ""
    echo "⚠️  IMPORTANT : Vous devez modifier .env !"
    echo "   1. Générez une clé secrète :"
    echo "      openssl rand -hex 32"
    echo "   2. Copiez-la dans .env à la ligne SECRET_KEY="
    echo ""
    read -p "Appuyez sur Entrée pour continuer ou Ctrl+C pour arrêter..."
fi

# Lancer Docker Compose
echo ""
echo "🐳 Lancement des conteneurs Docker..."
if command -v docker-compose &> /dev/null; then
    docker-compose up -d
else
    docker compose up -d
fi

# Attendre que le conteneur soit prêt
echo ""
echo "⏳ Attente du démarrage de l'application..."
echo "   (L'initialisation de la base de données se fait automatiquement)"
sleep 10

# Vérifier que le conteneur est démarré
echo ""
if command -v docker-compose &> /dev/null; then
    if docker-compose ps | grep -q "Up"; then
        echo "✅ Conteneur démarré avec succès"
    else
        echo "❌ Erreur : Le conteneur n'a pas démarré correctement"
        echo "   Vérifiez les logs : docker compose logs"
        exit 1
    fi
else
    if docker compose ps | grep -q "Up"; then
        echo "✅ Conteneur démarré avec succès"
    else
        echo "❌ Erreur : Le conteneur n'a pas démarré correctement"
        echo "   Vérifiez les logs : docker compose logs"
        exit 1
    fi
fi

echo ""
echo "✨ FilamentStock est prêt !"
echo ""
echo "📍 Accédez à l'application sur : http://localhost:5000"
echo ""
echo "📝 Commandes utiles :"
echo "   - Voir les logs    : docker compose logs -f"
echo "   - Arrêter          : docker compose down"
echo "   - Redémarrer       : docker compose restart"
echo ""
echo "🎉 Bon stockage de filaments !"

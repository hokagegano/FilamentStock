#!/bin/bash

# Script de correction et reconstruction Docker
set -e

echo "🔧 Correction du problème de volumes Docker"
echo "============================================"
echo ""

echo "📋 Étapes :"
echo "1. Arrêt du conteneur actuel"
echo "2. Suppression de l'image corrompue"
echo "3. Nettoyage des répertoires data/"
echo "4. Reconstruction de l'image (avec .dockerignore corrigé)"
echo "5. Redémarrage avec volumes corrects"
echo ""

# Arrêter et supprimer le conteneur
echo "🛑 Arrêt du conteneur..."
docker compose down 2>/dev/null || docker-compose down 2>/dev/null || true

# Supprimer l'image
echo "🗑️  Suppression de l'image corrompue..."
docker rmi filamentstock-release-filamentstock 2>/dev/null || true

# Nettoyer les répertoires data (optionnel - demander confirmation)
read -p "❓ Voulez-vous nettoyer les répertoires data/ ? (o/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Oo]$ ]]; then
    echo "🧹 Nettoyage de data/..."
    rm -rf data/
    mkdir -p data/instance data/qrcodes data/labels data/uploads
    chmod -R 755 data/
    echo "✅ Répertoires data/ nettoyés et recréés"
else
    echo "⏭️  Conservation des données existantes"
fi

# Reconstruire l'image
echo ""
echo "🏗️  Reconstruction de l'image Docker..."
echo "(Cela peut prendre quelques minutes)"
if command -v docker-compose &> /dev/null; then
    docker-compose build --no-cache
else
    docker compose build --no-cache
fi

# Démarrer
echo ""
echo "🚀 Démarrage du conteneur..."
if command -v docker-compose &> /dev/null; then
    docker-compose up -d
else
    docker compose up -d
fi

# Attendre le démarrage
echo ""
echo "⏳ Attente du démarrage (15 secondes)..."
sleep 15

# Vérifier les logs
echo ""
echo "📋 Logs du conteneur :"
echo "======================"
if command -v docker-compose &> /dev/null; then
    docker-compose logs --tail=50 filamentstock
else
    docker compose logs --tail=50 filamentstock
fi

echo ""
echo "✅ Conteneur redémarré !"
echo ""
echo "🔍 Vérification de la structure :"
echo "=================================="
docker exec filamentstock-app bash -c "echo '📁 /app/instance :' && ls -la /app/instance/ && echo '' && echo '📁 /app/data (ne devrait PAS exister) :' && (ls -la /app/data/ 2>/dev/null || echo 'OK - /app/data n'\''existe pas')"

echo ""
echo "📍 Application disponible sur : http://localhost:5000"
echo ""
echo "💡 Pour voir les logs en temps réel : docker compose logs -f"

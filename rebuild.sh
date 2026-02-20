#!/bin/bash

# Script de correction et redéploiement
# Exécutez ce script pour corriger le problème de volumes Docker

echo "🔧 Correction du déploiement Docker FilamentStock"
echo ""

# Arrêter
echo "1️⃣  Arrêt du conteneur..."
docker compose down -v 2>/dev/null || docker-compose down -v 2>/dev/null || true

# Supprimer l'image
echo "2️⃣  Suppression de l'image..."
docker rmi filamentstock-release-filamentstock 2>/dev/null || true

# Nettoyer data
echo "3️⃣  Nettoyage des données..."
rm -rf data/

# Créer les répertoires
echo "4️⃣  Création des répertoires..."
mkdir -p data/instance data/qrcodes data/labels data/uploads
chmod -R 755 data/

# Vérifier .env
if [ ! -f .env ]; then
    echo "5️⃣  Création du .env..."
    cp .env.docker.example .env
    SECRET=$(openssl rand -hex 32 2>/dev/null || python3 -c "import secrets; print(secrets.token_hex(32))")
    sed -i "s/changez-moi-par-une-cle-secrete-aleatoire-en-production/${SECRET}/" .env
else
    echo "5️⃣  .env existe déjà"
fi

# Reconstruire
echo "6️⃣  Reconstruction de l'image (peut prendre 2-3 minutes)..."
docker compose build --no-cache

# Démarrer
echo "7️⃣  Démarrage..."
docker compose up -d

# Attendre
echo "8️⃣  Attente de l'initialisation (20 secondes)..."
sleep 20

# Logs
echo ""
echo "📋 Derniers logs:"
echo "================="
docker compose logs --tail=20 filamentstock
echo ""

# Vérification finale
echo "🔍 Vérification:"
echo "================"
docker exec filamentstock-app bash -c '
if [ -f /app/instance/filamentstock.db ]; then
    echo "✅ Base de données: /app/instance/filamentstock.db existe"
    ls -lh /app/instance/filamentstock.db
else
    echo "❌ Base de données non trouvée!"
    exit 1
fi

if [ -d /app/data ]; then
    echo "⚠️  PROBLÈME: /app/data existe dans le conteneur!"
    exit 1
else
    echo "✅ /app/data n'\''existe pas (correct)"
fi
'

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ SUCCÈS ! L'application est prête"
    echo "📍 http://localhost:5000"
else
    echo ""
    echo "❌ Il y a encore un problème. Vérifiez les logs:"
    echo "   docker compose logs -f"
fi

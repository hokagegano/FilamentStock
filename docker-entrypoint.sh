#!/bin/bash
set -e

# Couleurs pour les logs
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Démarrage de FilamentStock...${NC}"

# Vérifier et créer les répertoires nécessaires s'ils n'existent pas
echo -e "${YELLOW}📁 Vérification des répertoires...${NC}"
mkdir -p /app/instance
mkdir -p /app/app/static/qrcodes
mkdir -p /app/app/static/labels
mkdir -p /app/app/static/uploads

# Vérifier si la base de données existe
if [ ! -f /app/instance/filamentstock.db ]; then
    echo -e "${YELLOW}🗄️  Base de données non trouvée. Initialisation...${NC}"
    
    # Initialiser la base de données
    python init_db.py
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ Base de données initialisée avec succès!${NC}"
    else
        echo -e "${RED}❌ Erreur lors de l'initialisation de la base de données${NC}"
        exit 1
    fi
else
    echo -e "${GREEN}✅ Base de données trouvée${NC}"
fi

# Vérifier que la base de données est accessible
if [ -r /app/instance/filamentstock.db ] && [ -w /app/instance/filamentstock.db ]; then
    echo -e "${GREEN}✅ Base de données accessible en lecture/écriture${NC}"
else
    echo -e "${RED}❌ Problème de permissions sur la base de données${NC}"
    ls -la /app/instance/
    exit 1
fi

echo -e "${GREEN}🌐 Démarrage du serveur Gunicorn...${NC}"
echo -e "${YELLOW}📍 Application disponible sur http://localhost:5000${NC}"

# Démarrer Gunicorn avec les paramètres fournis ou par défaut
exec gunicorn --bind 0.0.0.0:5000 \
    --workers 4 \
    --timeout 120 \
    --access-logfile - \
    --error-logfile - \
    --log-level info \
    "run:app"

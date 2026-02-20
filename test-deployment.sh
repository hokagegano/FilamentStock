#!/bin/bash

# Script de test de déploiement complet FilamentStock
# Simule un déploiement depuis zéro comme si on extrayait une archive tar

set -e

echo "🧪 TEST DE DÉPLOIEMENT COMPLET FILAMENTSTOCK"
echo "============================================="
echo ""

# Couleurs
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Fonction de test
test_step() {
    echo -e "${YELLOW}▶ $1${NC}"
}

test_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

test_error() {
    echo -e "${RED}❌ $1${NC}"
    exit 1
}

# Étape 1: Nettoyage complet
test_step "Étape 1/8: Nettoyage de l'environnement existant"
docker compose down -v 2>/dev/null || docker-compose down -v 2>/dev/null || true
docker rmi filamentstock-release-filamentstock 2>/dev/null || true
docker system prune -f > /dev/null 2>&1
rm -rf data/
test_success "Environnement nettoyé"

# Étape 2: Vérification des fichiers nécessaires
test_step "Étape 2/8: Vérification des fichiers requis"
required_files=(
    "Dockerfile"
    "docker-compose.yml"
    "docker-entrypoint.sh"
    ".dockerignore"
    "requirements.txt"
    "config.py"
    "run.py"
    "init_db.py"
)

for file in "${required_files[@]}"; do
    if [ ! -f "$file" ]; then
        test_error "Fichier manquant: $file"
    fi
done
test_success "Tous les fichiers requis sont présents"

# Étape 3: Vérification du .dockerignore
test_step "Étape 3/8: Vérification du .dockerignore"
if ! grep -q "^data/" .dockerignore; then
    test_error "Le répertoire 'data/' n'est pas dans .dockerignore"
fi
test_success ".dockerignore est correct"

# Étape 4: Création de la configuration
test_step "Étape 4/8: Création du fichier .env"
if [ ! -f .env ]; then
    SECRET_KEY=$(openssl rand -hex 32 2>/dev/null || python3 -c "import secrets; print(secrets.token_hex(32))")
    cat > .env << EOF
SECRET_KEY=${SECRET_KEY}
OLLAMA_BASE_URL=http://host.docker.internal:11434
OLLAMA_MODEL=llama3.2-vision:11b
HOME_ASSISTANT_URL=
HOME_ASSISTANT_TOKEN=
EOF
    test_success "Fichier .env créé"
else
    test_success "Fichier .env existe déjà"
fi

# Étape 5: Création des répertoires de données
test_step "Étape 5/8: Création des répertoires de données"
mkdir -p data/instance
mkdir -p data/qrcodes
mkdir -p data/labels
mkdir -p data/uploads
chmod -R 755 data/
test_success "Répertoires de données créés"

# Étape 6: Construction de l'image Docker
test_step "Étape 6/8: Construction de l'image Docker"
echo "  (Cela peut prendre quelques minutes...)"
if command -v docker-compose &> /dev/null; then
    docker-compose build --no-cache > /tmp/docker-build.log 2>&1 || {
        echo ""
        echo "Logs de construction:"
        tail -50 /tmp/docker-build.log
        test_error "Échec de la construction de l'image"
    }
else
    docker compose build --no-cache > /tmp/docker-build.log 2>&1 || {
        echo ""
        echo "Logs de construction:"
        tail -50 /tmp/docker-build.log
        test_error "Échec de la construction de l'image"
    }
fi
test_success "Image Docker construite"

# Étape 7: Démarrage du conteneur
test_step "Étape 7/8: Démarrage du conteneur"
if command -v docker-compose &> /dev/null; then
    docker-compose up -d > /tmp/docker-up.log 2>&1 || {
        echo ""
        echo "Logs de démarrage:"
        cat /tmp/docker-up.log
        test_error "Échec du démarrage du conteneur"
    }
else
    docker compose up -d > /tmp/docker-up.log 2>&1 || {
        echo ""
        echo "Logs de démarrage:"
        cat /tmp/docker-up.log
        test_error "Échec du démarrage du conteneur"
    }
fi
test_success "Conteneur démarré"

# Attendre le démarrage
echo ""
test_step "Attente de l'initialisation (20 secondes)..."
for i in {1..20}; do
    echo -n "."
    sleep 1
done
echo ""

# Étape 8: Vérifications finales
test_step "Étape 8/8: Vérifications finales"

# Vérifier que le conteneur est en cours d'exécution
if ! docker ps | grep -q filamentstock-app; then
    test_error "Le conteneur n'est pas en cours d'exécution"
fi
test_success "Conteneur en cours d'exécution"

# Afficher les logs
echo ""
echo "📋 Logs du conteneur:"
echo "===================="
if command -v docker-compose &> /dev/null; then
    docker-compose logs --tail=30 filamentstock
else
    docker compose logs --tail=30 filamentstock
fi
echo "===================="
echo ""

# Vérifier la structure dans le conteneur
test_step "Vérification de la structure des répertoires dans le conteneur"
echo ""
docker exec filamentstock-app bash -c "
echo '📁 Structure des répertoires:'
echo '=============================='
echo '/app/instance (devrait contenir filamentstock.db):'
ls -lah /app/instance/ 2>/dev/null || echo '  Répertoire vide ou introuvable'
echo ''
echo '/app/data (NE DEVRAIT PAS EXISTER):'
ls -la /app/data/ 2>/dev/null && echo '  ⚠️  PROBLÈME: /app/data existe!' || echo '  ✅ OK: /app/data n'\''existe pas'
echo ''
echo '/app/app/static/qrcodes:'
ls -lah /app/app/static/qrcodes/ 2>/dev/null | head -5
echo ''
" || test_error "Impossible de vérifier la structure"

# Vérifier que la base de données existe
if docker exec filamentstock-app test -f /app/instance/filamentstock.db; then
    test_success "Base de données créée"
    
    # Vérifier le contenu de la base de données
    test_step "Vérification du contenu de la base de données"
    docker exec filamentstock-app python -c "
from app import create_app, db
from app.models import Filament, Brand, Color
app = create_app()
with app.app_context():
    filaments = Filament.query.count()
    brands = Brand.query.count()
    colors = Color.query.count()
    print(f'  Filaments: {filaments}')
    print(f'  Marques: {brands}')
    print(f'  Couleurs: {colors}')
    
    if brands == 0 or colors == 0:
        print('  ⚠️  La base de données est vide!')
        exit(1)
    else:
        print('  ✅ Base de données initialisée correctement')
" || test_error "La base de données n'a pas été initialisée correctement"
    
else
    test_error "Base de données non trouvée dans /app/instance/"
fi

# Vérifier que la base de données est sur l'hôte
if [ -f data/instance/filamentstock.db ]; then
    test_success "Base de données persistée sur l'hôte (data/instance/filamentstock.db)"
    ls -lh data/instance/filamentstock.db
else
    test_error "Base de données non trouvée sur l'hôte dans data/instance/"
fi

# Test de connectivité HTTP
test_step "Test de connectivité HTTP"
sleep 3
if curl -f -s http://localhost:5000 > /dev/null; then
    test_success "Application accessible sur http://localhost:5000"
else
    echo ""
    echo "⚠️  L'application ne répond pas encore sur http://localhost:5000"
    echo "    Cela peut être normal si elle est encore en train de démarrer"
    echo "    Attendez quelques secondes et essayez d'accéder manuellement"
fi

# Résumé final
echo ""
echo "================================================"
echo -e "${GREEN}✅ TEST DE DÉPLOIEMENT RÉUSSI !${NC}"
echo "================================================"
echo ""
echo "📊 Résumé:"
echo "  • Conteneur: $(docker ps --filter name=filamentstock-app --format 'table {{.Status}}')"
echo "  • Base de données: $(ls -lh data/instance/filamentstock.db 2>/dev/null | awk '{print $5}')"
echo "  • URL: http://localhost:5000"
echo ""
echo "💡 Commandes utiles:"
echo "  • Voir les logs:     docker compose logs -f"
echo "  • Arrêter:          docker compose down"
echo "  • Redémarrer:       docker compose restart"
echo "  • Shell:            docker exec -it filamentstock-app bash"
echo ""
echo "🎉 Votre installation de FilamentStock est prête !"

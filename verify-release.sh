#!/bin/bash

# Script de vérification de la release FilamentStock
# Vérifie que tous les fichiers nécessaires sont présents

echo "🔍 Vérification de la release FilamentStock"
echo "==========================================="
echo ""

ERRORS=0

# Fonction de vérification
check_file() {
    if [ -f "$1" ]; then
        echo "✅ $1"
    else
        echo "❌ MANQUANT: $1"
        ((ERRORS++))
    fi
}

check_dir() {
    if [ -d "$1" ]; then
        echo "✅ $1/"
    else
        echo "❌ MANQUANT: $1/"
        ((ERRORS++))
    fi
}

echo "📄 Fichiers de documentation:"
check_file "README.md"
check_file "QUICKSTART.md"
check_file "DOCKER.md"
check_file "INSTALL.md"
check_file "ABOUT.md"
check_file "CONTRIBUTING.md"
check_file "PROJECT_STRUCTURE.md"
check_file "CHANGELOG.md"
check_file "RELEASE_NOTES.md"
check_file "LICENSE"
echo ""

echo "🐳 Fichiers Docker:"
check_file "Dockerfile"
check_file "docker-compose.yml"
check_file "docker-compose.postgres.yml"
check_file "docker-entrypoint.sh"
check_file ".dockerignore"
echo ""

echo "🔧 Scripts d'installation:"
check_file "start.sh"
check_file "start.bat"
check_file "start-docker.sh"
check_file "init_db.py"
echo ""

echo "⚙️  Configuration:"
check_file ".env.example"
check_file ".env.docker.example"
check_file ".gitignore"
check_file "requirements.txt"
check_file "requirements-dev.txt"
check_file "config.py"
check_file "run.py"
echo ""

echo "📁 Répertoires principaux:"
check_dir "app"
check_dir "app/models"
check_dir "app/routes"
check_dir "app/services"
check_dir "app/templates"
check_dir "app/static"
check_dir "migrations"
check_dir "tests"
echo ""

echo "🔐 Vérifications de sécurité:"
# Vérifier qu'il n'y a pas de fichiers sensibles
if [ -f ".env" ]; then
    echo "⚠️  ATTENTION: .env existe (ne devrait pas être commité)"
    ((ERRORS++))
else
    echo "✅ .env absent (correct)"
fi

if [ -f "instance/filamentstock.db" ]; then
    echo "⚠️  ATTENTION: instance/filamentstock.db existe (ne devrait pas être commité)"
    ((ERRORS++))
else
    echo "✅ Base de données absente (correct)"
fi

if [ -d "venv" ]; then
    echo "⚠️  ATTENTION: venv/ existe (ne devrait pas être commité)"
    ((ERRORS++))
else
    echo "✅ venv/ absent (correct)"
fi

if [ -d "__pycache__" ]; then
    echo "⚠️  ATTENTION: __pycache__/ existe (ne devrait pas être commité)"
    ((ERRORS++))
else
    echo "✅ __pycache__/ absent (correct)"
fi
echo ""

echo "🔍 Vérification des scripts exécutables:"
for script in start.sh start.bat start-docker.sh docker-entrypoint.sh; do
    if [ -f "$script" ]; then
        if [ -x "$script" ]; then
            echo "✅ $script est exécutable"
        else
            echo "⚠️  $script n'est pas exécutable (chmod +x requis)"
        fi
    fi
done
echo ""

echo "==========================================="
if [ $ERRORS -eq 0 ]; then
    echo "✅ Toutes les vérifications sont passées!"
    echo "🎉 La release est prête à être publiée sur GitHub"
    exit 0
else
    echo "❌ $ERRORS erreur(s) détectée(s)"
    echo "⚠️  Corrigez les problèmes avant de publier"
    exit 1
fi

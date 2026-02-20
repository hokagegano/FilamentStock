@echo off
REM Script de démarrage rapide pour FilamentStock (Windows)
REM Ce script configure et lance l'application en mode développement

echo 🚀 Démarrage de FilamentStock...
echo.

REM Vérifier si Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python n'est pas installé ou n'est pas dans le PATH
    echo Veuillez installer Python 3.10 ou supérieur depuis https://www.python.org
    pause
    exit /b 1
)

echo ✅ Python détecté

REM Vérifier si l'environnement virtuel existe
if not exist "venv\" (
    echo 📦 Création de l'environnement virtuel...
    python -m venv venv
    echo ✅ Environnement virtuel créé
)

REM Activer l'environnement virtuel
echo 🔧 Activation de l'environnement virtuel...
call venv\Scripts\activate.bat

REM Installer les dépendances
echo 📥 Installation des dépendances...
python -m pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
echo ✅ Dépendances installées

REM Vérifier si le fichier .env existe
if not exist ".env" (
    echo ⚙️  Création du fichier .env...
    copy .env.example .env
    echo ⚠️  ATTENTION: Pensez à modifier le fichier .env avec vos paramètres !
    echo.
)

REM Vérifier si la base de données existe
if not exist "instance\filamentstock.db" (
    echo 🗄️  Initialisation de la base de données...
    python init_db.py
    echo.
)

REM Lancer l'application
echo 🎉 Lancement de FilamentStock...
echo 📍 L'application sera accessible sur : http://localhost:5000
echo.
echo Pour arrêter l'application, appuyez sur Ctrl+C
echo.

python run.py

pause

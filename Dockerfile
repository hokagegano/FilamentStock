# Dockerfile pour FilamentStock
# Image de base Python 3.11 slim pour une image légère
FROM python:3.11-slim

# Définir les variables d'environnement
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_APP=run.py

# Créer un utilisateur non-root pour la sécurité
RUN useradd -m -u 1000 filamentstock && \
    mkdir -p /app && \
    chown -R filamentstock:filamentstock /app

# Définir le répertoire de travail
WORKDIR /app

# Installer les dépendances système nécessaires
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copier les fichiers de requirements en premier (pour le cache Docker)
COPY --chown=filamentstock:filamentstock requirements.txt .

# Installer les dépendances Python
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copier le script d'entrée en premier et le rendre exécutable
COPY docker-entrypoint.sh /usr/local/bin/
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

# Copier le reste de l'application
COPY --chown=filamentstock:filamentstock . .

# Changer vers l'utilisateur non-root
USER filamentstock

# Exposer le port 5000
EXPOSE 5000

# Point de santé pour Docker
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:5000/').raise_for_status()" || exit 1

# Utiliser le script d'entrée
ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]

# 🔧 INSTRUCTIONS DE CORRECTION DOCKER

## ❗ Problème identifié

Vous avez deux répertoires dans le conteneur :
- `/app/instance/` (vide)
- `/app/data/instance/` (avec le volume monté)

**Cause :** Le répertoire `data/` a été copié dans l'image Docker lors du build.

**Solution :** Ajouter `data/` au `.dockerignore` et reconstruire l'image.

---

## ✅ Corrections appliquées

1. ✅ Ajout de `data/` au `.dockerignore` (ligne 27)
2. ✅ Modification de `DATABASE_URL` pour utiliser chemin absolu : `sqlite:////app/instance/filamentstock.db`
3. ✅ Création du script de test `test-deployment.sh`

---

## 🚀 MARCHE À SUIVRE

### Étape 1 : Arrêter et nettoyer

```bash
cd ~/filamentstock-release

# Arrêter le conteneur actuel
docker compose down -v

# Supprimer l'image corrompue
docker rmi filamentstock-release-filamentstock

# Nettoyer les données (ou garder si vous voulez)
rm -rf data/
```

### Étape 2 : Lancer le test automatique

```bash
# Ce script va tout faire automatiquement
./test-deployment.sh
```

Le script va :
1. ✅ Nettoyer l'environnement
2. ✅ Vérifier les fichiers requis
3. ✅ Créer le .env
4. ✅ Créer les répertoires data/
5. ✅ Construire l'image (SANS copier data/)
6. ✅ Démarrer le conteneur
7. ✅ Attendre l'initialisation
8. ✅ Vérifier la structure et la base de données

### Étape 3 : Vérifications manuelles

Si le script réussit, vérifiez manuellement :

```bash
# 1. Vérifier qu'il n'y a PAS de /app/data dans le conteneur
docker exec filamentstock-app ls -la /app/ | grep data
# Résultat attendu: RIEN (data ne devrait pas exister)

# 2. Vérifier que /app/instance contient la base de données
docker exec filamentstock-app ls -la /app/instance/
# Résultat attendu: filamentstock.db

# 3. Vérifier que l'application fonctionne
curl http://localhost:5000
# Résultat attendu: HTML de la page d'accueil

# 4. Vérifier les logs
docker compose logs -f
# Résultat attendu: Aucune erreur, serveur Gunicorn démarré
```

---

## 🧪 Test de simulation tar

Pour simuler un déploiement depuis une archive tar (comme GitHub release) :

```bash
# 1. Créer une archive du répertoire release
cd ~/
tar -czf filamentstock-test.tar.gz filamentstock-release/ \
    --exclude='filamentstock-release/data' \
    --exclude='filamentstock-release/.env' \
    --exclude='filamentstock-release/.git'

# 2. Extraire dans un nouveau répertoire
mkdir -p /tmp/filamentstock-deploy-test
cd /tmp/filamentstock-deploy-test
tar -xzf ~/filamentstock-test.tar.gz
cd filamentstock-release/

# 3. Lancer le test de déploiement
./test-deployment.sh

# 4. Vérifier que tout fonctionne
curl http://localhost:5001  # Changez le port dans docker-compose si 5000 occupé
```

---

## 🔍 Débogage si ça ne fonctionne toujours pas

### Vérifier que data/ n'est PAS dans l'image

```bash
# Construire et inspecter l'image
docker compose build
docker run --rm filamentstock-release-filamentstock ls -la /app/

# Résultat attendu : PAS de répertoire 'data'
```

### Vérifier les volumes montés

```bash
docker inspect filamentstock-app | grep -A 20 "Mounts"

# Résultat attendu :
# ./data/instance montée sur /app/instance
```

### Vérifier la variable DATABASE_URL

```bash
docker exec filamentstock-app env | grep DATABASE_URL

# Résultat attendu :
# DATABASE_URL=sqlite:////app/instance/filamentstock.db
```

---

## 📝 Checklist

- [ ] `data/` est bien dans le `.dockerignore` (ligne 27)
- [ ] Conteneur actuel arrêté : `docker compose down -v`
- [ ] Image actuelle supprimée : `docker rmi filamentstock-release-filamentstock`
- [ ] Répertoire `data/` nettoyé : `rm -rf data/`
- [ ] Script de test lancé : `./test-deployment.sh`
- [ ] Vérification manuelle : `/app/data` n'existe PAS dans le conteneur
- [ ] Vérification manuelle : `/app/instance/filamentstock.db` existe
- [ ] Vérification manuelle : Application accessible sur http://localhost:5000

---

## ⚠️ Si le problème persiste

Si après reconstruction complète le problème persiste, il peut y avoir un problème de cache Docker. Faites un nettoyage complet :

```bash
docker compose down -v
docker rmi filamentstock-release-filamentstock
docker system prune -a --volumes -f
docker builder prune -a -f

# Puis reconstruire
docker compose build --no-cache
docker compose up -d
```

---

## 🎯 Ce qui devrait fonctionner

Après ces corrections, quand vous lancerez `docker compose up -d` :

1. L'image sera construite **SANS** le répertoire `data/` (grâce au .dockerignore)
2. Le volume `./data/instance` sera monté sur `/app/instance`
3. Le script d'entrée vérifiera `/app/instance/filamentstock.db`
4. Si absent, il lancera `init_db.py` qui créera la base dans `/app/instance/`
5. La base sera accessible ET persistée sur l'hôte dans `./data/instance/`

---

Exécutez maintenant : `./test-deployment.sh`

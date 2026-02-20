# 🤝 Guide de contribution - FilamentStock

Merci de votre intérêt pour contribuer à FilamentStock ! Ce document vous guide pour participer au projet.

## 📋 Table des matières

1. [Code de conduite](#code-de-conduite)
2. [Comment contribuer](#comment-contribuer)
3. [Signaler un bug](#signaler-un-bug)
4. [Proposer une fonctionnalité](#proposer-une-fonctionnalité)
5. [Soumettre du code](#soumettre-du-code)
6. [Standards de code](#standards-de-code)
7. [Structure des commits](#structure-des-commits)
8. [Tests](#tests)

---

## Code de conduite

En participant à ce projet, vous vous engagez à respecter les autres contributeurs et à maintenir un environnement accueillant et inclusif.

### Principes

- ✅ Soyez respectueux et constructif
- ✅ Acceptez les critiques constructives
- ✅ Concentrez-vous sur ce qui est meilleur pour la communauté
- ❌ Évitez le langage offensant ou les attaques personnelles

---

## Comment contribuer

Il existe plusieurs façons de contribuer à FilamentStock :

### 1. 🐛 Signaler des bugs

Vous avez trouvé un bug ? Aidez-nous à l'identifier !

### 2. 💡 Proposer des fonctionnalités

Vous avez une idée pour améliorer FilamentStock ? Partagez-la !

### 3. 📝 Améliorer la documentation

La documentation peut toujours être améliorée (README, guides, commentaires).

### 4. 💻 Contribuer du code

Corrigez des bugs ou implémentez de nouvelles fonctionnalités.

### 5. 🌍 Traduire l'interface

Aidez à rendre FilamentStock accessible dans d'autres langues.

### 6. 🎨 Améliorer le design

Proposez des améliorations d'interface ou d'expérience utilisateur.

---

## Signaler un bug

### Avant de signaler

1. Vérifiez que le bug n'a pas déjà été signalé dans les [Issues](../../issues)
2. Assurez-vous que vous utilisez la dernière version
3. Reproduisez le bug pour confirmer qu'il est consistant

### Comment signaler

Créez une nouvelle issue avec :

**Titre clair et descriptif**
```
[BUG] Le scanner ne détecte pas les couleurs sur les étiquettes Bambu Lab
```

**Description détaillée**
```markdown
## Description
Le scanner IA ne parvient pas à extraire la couleur des étiquettes Bambu Lab.

## Étapes pour reproduire
1. Aller sur /vision/
2. Uploader une photo d'étiquette Bambu Lab
3. Lancer l'analyse
4. Observer que le champ couleur reste vide

## Comportement attendu
La couleur devrait être détectée automatiquement

## Comportement actuel
Le champ couleur reste vide

## Environnement
- OS: Ubuntu 22.04
- Python: 3.11.2
- Ollama: 0.1.20
- Modèle: llama3.2-vision:11b

## Logs
[Coller les logs pertinents]

## Captures d'écran
[Si applicable]
```

---

## Proposer une fonctionnalité

### Avant de proposer

1. Vérifiez la [Roadmap](ABOUT.md#roadmap) pour voir si c'est déjà prévu
2. Recherchez dans les [Issues](../../issues) et [Discussions](../../discussions)
3. Réfléchissez à l'utilité pour la communauté

### Comment proposer

Créez une nouvelle discussion ou issue avec :

```markdown
## Fonctionnalité proposée
Export automatique du stock en PDF

## Problème résolu
Actuellement, il n'est pas possible de générer un rapport PDF du stock
pour l'imprimer ou l'envoyer par email.

## Solution proposée
Ajouter un bouton "Exporter en PDF" sur la page dashboard qui génère
un PDF avec :
- Liste complète des bobines
- Graphiques
- Valeur totale du stock

## Alternatives considérées
- Export CSV (moins lisible)
- Impression directe (pas de sauvegarde)

## Bénéfices
- Archivage facile
- Partage avec équipe
- Rapport pour comptabilité

## Ressources nécessaires
- Bibliothèque : ReportLab ou WeasyPrint
- Template PDF à créer
- Route d'export à ajouter
```

---

## Soumettre du code

### 1. Fork et clone

```bash
# Forker le dépôt sur GitHub
# Puis cloner votre fork
git clone https://github.com/VOTRE_USERNAME/filamentstock.git
cd filamentstock
```

### 2. Créer une branche

```bash
git checkout -b feature/ma-nouvelle-fonctionnalite
# ou
git checkout -b fix/correction-bug-scanner
```

**Convention de nommage des branches :**
- `feature/` - Nouvelle fonctionnalité
- `fix/` - Correction de bug
- `docs/` - Documentation
- `refactor/` - Refactoring
- `test/` - Ajout de tests

### 3. Installer l'environnement de développement

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

pip install -r requirements-dev.txt
cp .env.example .env
python init_db.py
```

### 4. Faire vos modifications

- Écrivez du code propre et lisible
- Commentez les parties complexes
- Suivez les standards de code (voir ci-dessous)
- Ajoutez des tests si applicable

### 5. Tester vos modifications

```bash
# Lancer les tests
pytest

# Vérifier la couverture
pytest --cov=app

# Formater le code
black app/

# Vérifier le style
flake8 app/
```

### 6. Committer vos changements

```bash
git add .
git commit -m "feat: ajout export PDF du stock"
```

Voir [Structure des commits](#structure-des-commits) pour le format.

### 7. Pousser et créer une Pull Request

```bash
git push origin feature/ma-nouvelle-fonctionnalite
```

Puis sur GitHub :
1. Cliquez sur "Compare & pull request"
2. Remplissez le template de PR
3. Attendez la review

---

## Standards de code

### Python (PEP 8)

```python
# ✅ Bon
def calculate_remaining_weight(spool, usage):
    """Calcule le poids restant d'une bobine après utilisation.
    
    Args:
        spool: Objet Spool
        usage: Poids utilisé en grammes
        
    Returns:
        float: Poids restant en grammes
    """
    return spool.current_weight - usage

# ❌ Mauvais
def calc(s,u):
    return s.current_weight-u
```

### Conventions

- **Indentation** : 4 espaces (pas de tabs)
- **Longueur de ligne** : Max 88 caractères (Black)
- **Nommage** :
  - Variables/fonctions : `snake_case`
  - Classes : `PascalCase`
  - Constantes : `UPPER_CASE`
- **Docstrings** : Format Google
- **Imports** : Organisés (stdlib, third-party, local)

### HTML/Jinja2

```html
<!-- ✅ Bon -->
<div class="flex items-center justify-between p-4">
    {% if spool.current_weight < spool.low_stock_threshold %}
        <span class="text-red-600 font-bold">Stock bas</span>
    {% endif %}
</div>

<!-- ❌ Mauvais -->
<div class="flex items-center justify-between p-4">{% if spool.current_weight < spool.low_stock_threshold %}<span class="text-red-600 font-bold">Stock bas</span>{% endif %}</div>
```

---

## Structure des commits

Nous suivons la convention [Conventional Commits](https://www.conventionalcommits.org/).

### Format

```
<type>(<scope>): <description>

[corps optionnel]

[footer optionnel]
```

### Types

- **feat** : Nouvelle fonctionnalité
- **fix** : Correction de bug
- **docs** : Documentation
- **style** : Formatage (pas de changement de code)
- **refactor** : Refactoring (pas de nouvelle fonctionnalité ni de bug)
- **test** : Ajout de tests
- **chore** : Maintenance (dépendances, config, etc.)

### Exemples

```bash
# Nouvelle fonctionnalité
git commit -m "feat(scanner): ajout détection automatique du diamètre"

# Correction de bug
git commit -m "fix(dashboard): correction calcul valeur totale du stock"

# Documentation
git commit -m "docs(readme): ajout section déploiement Docker"

# Refactoring
git commit -m "refactor(services): extraction logique QR code en service"

# Tests
git commit -m "test(models): ajout tests unitaires pour Spool"
```

### Scope (optionnel)

Indique la partie du code concernée :
- `scanner`, `dashboard`, `api`, `ams`
- `models`, `routes`, `services`, `templates`
- `config`, `migrations`, `tests`

---

## Tests

### Lancer les tests

```bash
# Tous les tests
pytest

# Tests spécifiques
pytest tests/test_models.py
pytest tests/test_models.py::TestSpoolModel

# Avec couverture
pytest --cov=app --cov-report=html
```

### Écrire des tests

```python
# tests/test_models.py
import pytest
from app.models import Spool, Brand, FilamentType, Color

def test_spool_creation(app, db):
    """Test la création d'une bobine"""
    # Arrange
    brand = Brand(name="Test Brand")
    ftype = FilamentType(name="PLA")
    color = Color(name="White", hex_code="#FFFFFF")
    db.session.add_all([brand, ftype, color])
    db.session.commit()
    
    # Act
    spool = Spool(
        brand_id=brand.id,
        filament_type_id=ftype.id,
        color_id=color.id,
        diameter=1.75,
        initial_weight=1000,
        current_weight=800
    )
    db.session.add(spool)
    db.session.commit()
    
    # Assert
    assert spool.id is not None
    assert spool.current_weight == 800
    assert spool.remaining_percentage == 80
```

---

## 📞 Questions ?

- 💬 Créez une [Discussion](../../discussions)
- 📧 Contactez les mainteneurs
- 📖 Consultez la [documentation](README.md)

---

**Merci de contribuer à FilamentStock ! 🎉**

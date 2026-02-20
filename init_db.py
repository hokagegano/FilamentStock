"""
Script d'initialisation de la base de données FilamentStock
Crée les tables et ajoute les données essentielles (couleurs, types de filaments)
"""

from app import create_app, db
from app.models import Brand, FilamentType, Color

# Couleurs de base communes pour l'impression 3D
BASE_COLORS = [
    # Couleurs basiques
    {"name": "Blanc", "hex_code": "#FFFFFF"},
    {"name": "Noir", "hex_code": "#000000"},
    {"name": "Gris", "hex_code": "#808080"},
    # Couleurs primaires et secondaires
    {"name": "Rouge", "hex_code": "#FF0000"},
    {"name": "Bleu", "hex_code": "#0000FF"},
    {"name": "Vert", "hex_code": "#00FF00"},
    {"name": "Jaune", "hex_code": "#FFFF00"},
    {"name": "Orange", "hex_code": "#FFA500"},
    {"name": "Violet", "hex_code": "#800080"},
    {"name": "Rose", "hex_code": "#FFC0CB"},
    # Couleurs neutres
    {"name": "Beige", "hex_code": "#F5F5DC"},
    {"name": "Marron", "hex_code": "#8B4513"},
    {"name": "Transparent", "hex_code": "#E0E0E0"},
    # Couleurs vives
    {"name": "Cyan", "hex_code": "#00FFFF"},
    {"name": "Magenta", "hex_code": "#FF00FF"},
    {"name": "Lime", "hex_code": "#32CD32"},
    # Couleurs métalliques (représentation approximative)
    {"name": "Or", "hex_code": "#FFD700"},
    {"name": "Argent", "hex_code": "#C0C0C0"},
    {"name": "Bronze", "hex_code": "#CD7F32"},
    {"name": "Cuivre", "hex_code": "#B87333"},
]

# Types de filaments communs
FILAMENT_TYPES = [
    {
        "name": "PLA",
        "description": "Acide polylactique - Facile à imprimer, biodégradable, idéal pour débuter",
    },
    {
        "name": "PETG",
        "description": "Polyéthylène téréphtalate glycolisé - Résistant, flexible, bonne adhérence",
    },
    {
        "name": "ABS",
        "description": "Acrylonitrile butadiène styrène - Résistant, température élevée, nécessite plateau chauffant",
    },
    {
        "name": "TPU",
        "description": "Polyuréthane thermoplastique - Flexible, élastique, résistant à l'abrasion",
    },
    {
        "name": "HIPS",
        "description": "Polystyrène choc - Utilisé comme support soluble, léger",
    },
    {
        "name": "Nylon",
        "description": "Polyamide - Très résistant, flexible, absorbe l'humidité",
    },
    {
        "name": "ASA",
        "description": "Acrylonitrile styrène acrylate - Résistant aux UV, similaire à l'ABS",
    },
    {
        "name": "PC",
        "description": "Polycarbonate - Très résistant, haute température, transparent",
    },
    {"name": "PVA", "description": "Alcool polyvinylique - Support soluble dans l'eau"},
    {
        "name": "Wood",
        "description": "PLA avec fibres de bois - Aspect bois, texture unique",
    },
]

# Marques populaires (quelques exemples de base)
BASE_BRANDS = [
    {"name": "Bambu Lab", "website": "https://bambulab.com"},
    {"name": "Prusa", "website": "https://www.prusa3d.com"},
    {"name": "eSun", "website": "https://www.esun3d.com"},
    {"name": "Polymaker", "website": "https://polymaker.com"},
    {"name": "3DJake", "website": "https://www.3djake.com"},
    {"name": "Filamentum", "website": "https://filamentum.com"},
    {"name": "ColorFabb", "website": "https://colorfabb.com"},
    {"name": "Generic", "website": None},
]


def init_database():
    """Initialise la base de données avec les données de base"""

    app = create_app()

    with app.app_context():
        print("🗄️  Création des tables...")
        db.create_all()
        print("✅ Tables créées avec succès")

        # Ajouter les couleurs de base
        print("\n🎨 Ajout des couleurs de base...")
        colors_added = 0
        for color_data in BASE_COLORS:
            # Vérifier si la couleur existe déjà
            existing = Color.query.filter_by(name=color_data["name"]).first()
            if not existing:
                color = Color(**color_data)
                db.session.add(color)
                colors_added += 1

        db.session.commit()
        print(f"✅ {colors_added} couleurs ajoutées")

        # Ajouter les types de filaments
        print("\n📦 Ajout des types de filaments...")
        types_added = 0
        for ftype_data in FILAMENT_TYPES:
            # Vérifier si le type existe déjà
            existing = FilamentType.query.filter_by(name=ftype_data["name"]).first()
            if not existing:
                ftype = FilamentType(**ftype_data)
                db.session.add(ftype)
                types_added += 1

        db.session.commit()
        print(f"✅ {types_added} types de filaments ajoutés")

        # Ajouter les marques de base
        print("\n🏷️  Ajout des marques de base...")
        brands_added = 0
        for brand_data in BASE_BRANDS:
            # Vérifier si la marque existe déjà
            existing = Brand.query.filter_by(name=brand_data["name"]).first()
            if not existing:
                brand = Brand(**brand_data)
                db.session.add(brand)
                brands_added += 1

        db.session.commit()
        print(f"✅ {brands_added} marques ajoutées")

        print("\n✨ Base de données initialisée avec succès !")
        print("\n📊 Résumé :")
        print(f"   - {Color.query.count()} couleurs disponibles")
        print(f"   - {FilamentType.query.count()} types de filaments")
        print(f"   - {Brand.query.count()} marques")
        print("\n🚀 Vous pouvez maintenant lancer l'application avec : python run.py")


if __name__ == "__main__":
    init_database()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Point d'entrée de l'application FilamentStock
Fournit les commandes CLI pour l'initialisation et l'exécution
"""

import os
import click
from app import create_app, db
from app.models import Brand, FilamentType, Color, Spool, UsageHistory, VisionFeedback

# Créer l'instance de l'application
app = create_app()


@app.shell_context_processor
def make_shell_context():
    """
    Rend les objets disponibles dans le shell Flask
    Usage: flask shell
    """
    return {
        "db": db,
        "Brand": Brand,
        "FilamentType": FilamentType,
        "Color": Color,
        "Spool": Spool,
        "UsageHistory": UsageHistory,
        "VisionFeedback": VisionFeedback,
    }


@app.cli.command()
def init_db():
    """
    Initialise la base de données avec des données de test
    Usage: flask init-db
    """
    click.echo("🔄 Initialisation de la base de données...")

    # Vérifier si des données existent déjà
    if Brand.query.first() or FilamentType.query.first() or Color.query.first():
        if not click.confirm("⚠️  Des données existent déjà. Voulez-vous les écraser ?"):
            click.echo("❌ Initialisation annulée.")
            return

        # Supprimer toutes les données existantes
        click.echo("🗑️  Suppression des données existantes...")
        UsageHistory.query.delete()
        VisionFeedback.query.delete()
        Spool.query.delete()
        Color.query.delete()
        FilamentType.query.delete()
        Brand.query.delete()
        db.session.commit()

    # Créer les marques
    click.echo("📦 Création des marques...")
    brands_data = [
        {"name": "eSun", "website": "https://www.esun3d.com"},
        {"name": "Polymaker", "website": "https://polymaker.com"},
        {"name": "Prusament", "website": "https://prusament.com"},
        {"name": "Filamentum", "website": "https://filamentum.com"},
        {"name": "Sunlu", "website": "https://www.sunlu.com"},
    ]

    brands = []
    for brand_data in brands_data:
        brand = Brand(**brand_data)
        db.session.add(brand)
        brands.append(brand)
        click.echo(f"  ✓ {brand_data['name']}")

    db.session.commit()

    # Créer les types de filament
    click.echo("🧬 Création des types de filament...")
    types_data = [
        {
            "name": "PLA",
            "description": "Acide polylactique - Facile à imprimer, biodégradable",
            "print_temp_min": 190,
            "print_temp_max": 220,
            "bed_temp": 55,
        },
        {
            "name": "PLA+",
            "description": "PLA amélioré - Plus résistant et flexible que le PLA standard",
            "print_temp_min": 200,
            "print_temp_max": 230,
            "bed_temp": 60,
        },
        {
            "name": "PETG",
            "description": "Polyéthylène téréphtalate glycolisé - Résistant et durable",
            "print_temp_min": 220,
            "print_temp_max": 250,
            "bed_temp": 75,
        },
        {
            "name": "ABS",
            "description": "Acrylonitrile butadiène styrène - Résistant à la chaleur",
            "print_temp_min": 230,
            "print_temp_max": 260,
            "bed_temp": 100,
        },
        {
            "name": "TPU",
            "description": "Polyuréthane thermoplastique - Flexible et élastique",
            "print_temp_min": 210,
            "print_temp_max": 240,
            "bed_temp": 50,
        },
        {
            "name": "ASA",
            "description": "Acrylonitrile styrène acrylate - Résistant aux UV",
            "print_temp_min": 240,
            "print_temp_max": 270,
            "bed_temp": 100,
        },
    ]

    types = []
    for type_data in types_data:
        filament_type = FilamentType(**type_data)
        db.session.add(filament_type)
        types.append(filament_type)
        click.echo(
            f"  ✓ {type_data['name']} ({type_data['print_temp_min']}-{type_data['print_temp_max']}°C)"
        )

    db.session.commit()

    # Créer les couleurs
    click.echo("🎨 Création des couleurs...")
    colors_data = [
        {"name": "Noir", "hex_code": "#000000"},
        {"name": "Blanc", "hex_code": "#FFFFFF"},
        {"name": "Rouge", "hex_code": "#FF0000"},
        {"name": "Bleu", "hex_code": "#0000FF"},
        {"name": "Vert", "hex_code": "#00FF00"},
        {"name": "Jaune", "hex_code": "#FFFF00"},
        {"name": "Orange", "hex_code": "#FF8800"},
        {"name": "Violet", "hex_code": "#8800FF"},
        {"name": "Gris", "hex_code": "#808080"},
        {"name": "Transparent", "hex_code": "#FFFFFF"},
        {"name": "Bleu ciel", "hex_code": "#87CEEB"},
        {"name": "Rose", "hex_code": "#FFC0CB"},
    ]

    colors = []
    for color_data in colors_data:
        color = Color(**color_data)
        db.session.add(color)
        colors.append(color)
        click.echo(f"  ✓ {color_data['name']} ({color_data['hex_code']})")

    db.session.commit()

    click.echo("✅ Base de données initialisée avec succès !")
    click.echo(f"   - {len(brands)} marques")
    click.echo(f"   - {len(types)} types de filament")
    click.echo(f"   - {len(colors)} couleurs")


@app.cli.command()
def create_test_spool():
    """
    Crée une bobine de test pour vérifier le système
    Usage: flask create-test-spool
    """
    click.echo("🧪 Création d'une bobine de test...")

    # Récupérer les premières entrées de chaque type
    brand = Brand.query.first()
    filament_type = FilamentType.query.first()
    color = Color.query.first()

    if not brand or not filament_type or not color:
        click.echo(
            '❌ Erreur: Veuillez d\'abord initialiser la base de données avec "flask init-db"'
        )
        return

    # Créer une bobine de test
    test_spool = Spool(
        brand_id=brand.id,
        filament_type_id=filament_type.id,
        color_id=color.id,
        diameter=1.75,
        weight_new=1000.0,
        weight_current=750.0,
        purchase_date="2024-01-15",
        price=25.99,
        location="Étagère A1",
        notes="Bobine de test créée automatiquement",
    )

    db.session.add(test_spool)
    db.session.commit()

    click.echo(f"✅ Bobine de test créée avec succès !")
    click.echo(f"   - Marque: {brand.name}")
    click.echo(f"   - Type: {filament_type.name}")
    click.echo(f"   - Couleur: {color.name}")
    click.echo(f"   - Poids: {test_spool.weight_current}g / {test_spool.weight_new}g")


if __name__ == "__main__":
    # S'assurer qu'on est dans le bon répertoire
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)

    # Créer les répertoires nécessaires s'ils n'existent pas
    os.makedirs("instance", exist_ok=True)
    os.makedirs("app/static/uploads", exist_ok=True)
    os.makedirs("app/static/qrcodes", exist_ok=True)

    # Lancer l'application
    app.run(debug=True, host="0.0.0.0", port=5000)

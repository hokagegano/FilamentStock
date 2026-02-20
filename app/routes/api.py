"""
Routes API REST - Sprint 4
API complète pour toutes les ressources
"""

from flask import Blueprint, jsonify, request
from app import db
from app.models import Brand, FilamentType, Color, Spool, UsageHistory, VisionFeedback

bp = Blueprint("api", __name__)


# =============== STATUS ===============


@bp.route("/status")
def status():
    """Vérifier le statut de l'API"""
    return jsonify({"status": "ok", "version": "1.0", "message": "FilamentStock API"})


# =============== SPOOLS ===============


@bp.route("/spools", methods=["GET"])
def get_spools():
    """Liste toutes les bobines"""
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)

    spools = Spool.query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify(
        {
            "spools": [spool.to_dict() for spool in spools.items],
            "total": spools.total,
            "pages": spools.pages,
            "page": page,
        }
    )


@bp.route("/spools/<int:spool_id>", methods=["GET"])
def get_spool(spool_id):
    """Détail d'une bobine"""
    spool = Spool.query.get_or_404(spool_id)
    return jsonify(spool.to_dict())


@bp.route("/spools", methods=["POST"])
def create_spool():
    """Créer une nouvelle bobine"""
    data = request.get_json()

    try:
        spool = Spool(
            brand_id=data.get("brand_id"),
            filament_type_id=data.get("filament_type_id"),
            color_id=data.get("color_id"),
            diameter=data.get("diameter"),
            weight_new=data.get("weight_new"),
            current_weight=data.get("current_weight"),
            low_stock_threshold=data.get("low_stock_threshold", 200),
            purchase_date=data.get("purchase_date"),
            price=data.get("price"),
            location=data.get("location"),
            notes=data.get("notes"),
        )

        db.session.add(spool)
        db.session.commit()

        return jsonify(spool.to_dict()), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


@bp.route("/spools/<int:spool_id>", methods=["PUT"])
def update_spool(spool_id):
    """Mettre à jour une bobine"""
    spool = Spool.query.get_or_404(spool_id)
    data = request.get_json()

    try:
        for key, value in data.items():
            if hasattr(spool, key):
                setattr(spool, key, value)

        db.session.commit()
        return jsonify(spool.to_dict())

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


@bp.route("/spools/<int:spool_id>", methods=["DELETE"])
def delete_spool(spool_id):
    """Supprimer une bobine"""
    spool = Spool.query.get_or_404(spool_id)

    try:
        db.session.delete(spool)
        db.session.commit()
        return jsonify({"message": "Bobine supprimée"}), 204
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


# =============== BRANDS ===============


@bp.route("/brands", methods=["GET"])
def get_brands():
    """Liste toutes les marques"""
    brands = Brand.query.order_by(Brand.name).all()
    return jsonify({"brands": [brand.to_dict() for brand in brands]})


@bp.route("/brands", methods=["POST"])
def create_brand():
    """Créer une marque"""
    data = request.get_json()

    try:
        brand = Brand(name=data.get("name"), website=data.get("website"))
        db.session.add(brand)
        db.session.commit()
        return jsonify(brand.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


# =============== FILAMENT TYPES ===============


@bp.route("/types", methods=["GET"])
def get_filament_types():
    """Liste tous les types"""
    types = FilamentType.query.order_by(FilamentType.name).all()
    return jsonify({"types": [t.to_dict() for t in types]})


@bp.route("/types", methods=["POST"])
def create_filament_type():
    """Créer un type"""
    data = request.get_json()

    try:
        filament_type = FilamentType(
            name=data.get("name"),
            description=data.get("description"),
            print_temp_min=data.get("print_temp_min"),
            print_temp_max=data.get("print_temp_max"),
            bed_temp=data.get("bed_temp"),
        )
        db.session.add(filament_type)
        db.session.commit()
        return jsonify(filament_type.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


# =============== COLORS ===============


@bp.route("/colors", methods=["GET"])
def get_colors():
    """Liste toutes les couleurs"""
    colors = Color.query.order_by(Color.name).all()
    return jsonify({"colors": [color.to_dict() for color in colors]})


@bp.route("/colors", methods=["POST"])
def create_color():
    """Créer une couleur"""
    data = request.get_json()

    try:
        color = Color(name=data.get("name"), hex_code=data.get("hex_code"))
        db.session.add(color)
        db.session.commit()
        return jsonify(color.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 400


# =============== STATISTICS ===============


@bp.route("/stats", methods=["GET"])
def get_statistics():
    """Statistiques globales"""
    stats = {
        "total_spools": Spool.query.count(),
        "total_brands": Brand.query.count(),
        "total_types": FilamentType.query.count(),
        "total_colors": Color.query.count(),
        "low_stock_count": Spool.query.filter(
            Spool.current_weight < Spool.low_stock_threshold
        ).count(),
        "total_weight": db.session.query(db.func.sum(Spool.current_weight)).scalar()
        or 0,
        "total_value": db.session.query(db.func.sum(Spool.purchase_price))
        .filter(Spool.purchase_price.isnot(None))
        .scalar()
        or 0,
    }

    return jsonify(stats)


# =============== SEARCH ===============


@bp.route("/search", methods=["GET"])
def search():
    """Recherche globale"""
    query = request.args.get("q", "")

    if not query:
        return jsonify({"results": []})

    # Rechercher dans les bobines
    spools = (
        Spool.query.join(Brand)
        .join(FilamentType)
        .join(Color)
        .filter(
            db.or_(
                Brand.name.ilike(f"%{query}%"),
                FilamentType.name.ilike(f"%{query}%"),
                Color.name.ilike(f"%{query}%"),
                Spool.location.ilike(f"%{query}%"),
                Spool.notes.ilike(f"%{query}%"),
            )
        )
        .limit(20)
        .all()
    )

    results = {"spools": [spool.to_dict() for spool in spools], "count": len(spools)}

    return jsonify(results)

"""
Routes Vision AI (Scanner d'étiquettes)
"""

import os
from datetime import datetime
from flask import Blueprint, jsonify, request, render_template, current_app
from werkzeug.utils import secure_filename
from app import db
from app.models import Brand, FilamentType, Color, Spool, VisionFeedback
from app.services.ollama_service import ollama_service
from app.services.qrcode_service import qrcode_service

bp = Blueprint("vision", __name__, url_prefix="/vision")

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "bmp", "webp"}


def allowed_file(filename):
    """Vérifier si l'extension du fichier est autorisée"""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@bp.route("/")
def scanner():
    """Page du scanner d'étiquettes"""
    # Charger les données pour les dropdowns
    brands = Brand.query.order_by(Brand.name).all()
    filament_types = FilamentType.query.order_by(FilamentType.name).all()
    colors = Color.query.order_by(Color.name).all()

    return render_template(
        "vision/scanner.html",
        brands=brands,
        filament_types=filament_types,
        colors=colors,
    )


@bp.route("/status")
def check_status():
    """Vérifier si Ollama est accessible"""
    result = ollama_service.check_connection()
    return jsonify(result)


@bp.route("/analyze", methods=["POST"])
def analyze():
    """
    Analyser une image d'étiquette uploadée
    Accepte un fichier image et retourne les données extraites
    """
    # Vérifier qu'un fichier a été envoyé
    if "image" not in request.files:
        return jsonify({"success": False, "error": "Aucune image fournie"}), 400

    file = request.files["image"]

    if file.filename == "":
        return jsonify({"success": False, "error": "Aucun fichier sélectionné"}), 400

    if not allowed_file(file.filename):
        return jsonify(
            {
                "success": False,
                "error": "Type de fichier non autorisé. Utilisez: "
                + ", ".join(ALLOWED_EXTENSIONS),
            }
        ), 400

    try:
        # Sauvegarder l'image
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{filename}"

        upload_folder = current_app.config["UPLOAD_FOLDER"]
        os.makedirs(upload_folder, exist_ok=True)

        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)

        # Analyser avec Ollama
        result = ollama_service.analyze_label_image(filepath)

        if not result["success"]:
            return jsonify(result), 500

        # Enrichir avec les IDs de la base de données
        extracted_data = result["data"]
        enriched_data = _enrich_with_database_ids(extracted_data)

        return jsonify({"success": True, "data": enriched_data, "image_path": filename})

    except Exception as e:
        return jsonify(
            {"success": False, "error": f"Erreur lors du traitement: {str(e)}"}
        ), 500


@bp.route("/save-spool", methods=["POST"])
def save_spool():
    """
    Sauvegarder une bobine depuis le scanner
    Crée les marques/types/couleurs si nécessaire
    """
    data = request.get_json()

    if not data:
        return jsonify({"success": False, "error": "Données manquantes"}), 400

    try:
        # Gérer la marque (créer si nécessaire)
        brand_id = data.get("brand_id")
        if brand_id == "new":
            brand_name = data.get("brand_name")
            if not brand_name:
                return jsonify({"success": False, "error": "Nom de marque requis"}), 400

            # Vérifier si existe déjà
            brand = Brand.query.filter(Brand.name.ilike(brand_name)).first()
            if not brand:
                brand = Brand(name=brand_name, website=data.get("brand_website"))
                db.session.add(brand)
                db.session.flush()
            brand_id = brand.id

        # Gérer le type de filament (créer si nécessaire)
        filament_type_id = data.get("filament_type_id")
        if filament_type_id == "new":
            type_name = data.get("filament_type_name")
            if not type_name:
                return jsonify({"success": False, "error": "Nom de type requis"}), 400

            # Vérifier si existe déjà
            filament_type = FilamentType.query.filter(
                FilamentType.name.ilike(type_name)
            ).first()
            if not filament_type:
                filament_type = FilamentType(
                    name=type_name, description=data.get("type_description")
                )
                db.session.add(filament_type)
                db.session.flush()
            filament_type_id = filament_type.id

        # Gérer la couleur (créer si nécessaire)
        color_id = data.get("color_id")
        if color_id == "new":
            color_name = data.get("color_name")
            color_hex = data.get("color_hex", "#000000")
            if not color_name:
                return jsonify(
                    {"success": False, "error": "Nom de couleur requis"}
                ), 400

            # Vérifier si existe déjà
            color = Color.query.filter(Color.name.ilike(color_name)).first()
            if not color:
                color = Color(name=color_name, hex_code=color_hex)
                db.session.add(color)
                db.session.flush()
            color_id = color.id

        # Créer la bobine
        from datetime import date

        spool = Spool(
            brand_id=brand_id,
            filament_type_id=filament_type_id,
            color_id=color_id,
            diameter=data.get("diameter", 1.75),
            initial_weight=data.get("weight_new", 1000),
            current_weight=data.get("current_weight", data.get("weight_new", 1000)),
            low_stock_threshold=data.get("low_stock_threshold", 200),
            purchase_date=date.today(),
            purchase_price=data.get("price"),
            storage_location=data.get("location"),
            notes=data.get("notes"),
        )

        db.session.add(spool)
        db.session.commit()

        # Générer le QR code pour la bobine
        qrcode_service.generate_qrcode_for_spool(spool.id)

        return jsonify(
            {
                "success": True,
                "message": "Bobine créée avec succès !",
                "spool_id": spool.id,
            }
        )

    except Exception as e:
        db.session.rollback()
        return jsonify(
            {"success": False, "error": f"Erreur lors de la création: {str(e)}"}
        ), 500


@bp.route("/feedback", methods=["POST"])
def submit_feedback():
    """
    Soumettre un feedback sur l'analyse d'une image
    Permet d'améliorer le système avec le temps
    """
    data = request.get_json()

    if not data:
        return jsonify({"success": False, "error": "Données manquantes"}), 400

    try:
        feedback = VisionFeedback(
            spool_id=data.get("spool_id"),
            image_path=data.get("image_path"),
            extracted_data=data.get("extracted_data"),
            corrected_data=data.get("corrected_data"),
            user_comment=data.get("user_comment"),
            accuracy_rating=data.get("accuracy_rating"),
        )

        db.session.add(feedback)
        db.session.commit()

        return jsonify(
            {
                "success": True,
                "message": "Feedback enregistré avec succès",
                "feedback_id": feedback.id,
            }
        )

    except Exception as e:
        db.session.rollback()
        return jsonify(
            {"success": False, "error": f"Erreur lors de l'enregistrement: {str(e)}"}
        ), 500


@bp.route("/history")
def scan_history():
    """Afficher l'historique des scans"""
    page = request.args.get("page", 1, type=int)
    per_page = 20

    feedbacks = VisionFeedback.query.order_by(
        VisionFeedback.created_at.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)

    return render_template("vision/history.html", feedbacks=feedbacks)


def _enrich_with_database_ids(extracted_data):
    """
    Enrichir les données extraites avec les IDs de la base de données
    Recherche les correspondances pour brand, filament_type et color
    """
    enriched = extracted_data.copy()

    # Rechercher la marque
    if extracted_data.get("brand"):
        brand = Brand.query.filter(
            Brand.name.ilike(f"%{extracted_data['brand']}%")
        ).first()
        if brand:
            enriched["brand_id"] = brand.id
            enriched["brand_name"] = brand.name
        else:
            enriched["brand_id"] = None
            enriched["brand_name"] = extracted_data["brand"]
            enriched["brand_suggestion"] = "create_new"

    # Rechercher le type de filament
    if extracted_data.get("filament_type"):
        filament_type = FilamentType.query.filter(
            FilamentType.name.ilike(f"%{extracted_data['filament_type']}%")
        ).first()
        if filament_type:
            enriched["filament_type_id"] = filament_type.id
            enriched["filament_type_name"] = filament_type.name
        else:
            enriched["filament_type_id"] = None
            enriched["filament_type_name"] = extracted_data["filament_type"]
            enriched["filament_type_suggestion"] = "create_new"

    # Rechercher la couleur
    if extracted_data.get("color"):
        color = Color.query.filter(
            Color.name.ilike(f"%{extracted_data['color']}%")
        ).first()
        if color:
            enriched["color_id"] = color.id
            enriched["color_name"] = color.name
            enriched["color_hex"] = color.hex_code
        else:
            enriched["color_id"] = None
            enriched["color_name"] = extracted_data["color"]
            enriched["color_suggestion"] = "create_new"

    return enriched

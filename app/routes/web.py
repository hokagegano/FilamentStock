"""
Routes web (pages HTML) - CRUD complet
"""

from datetime import datetime
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    jsonify,
    abort,
    send_file,
    Response,
)
from app import db
from app.models import Brand, FilamentType, Color, Spool, UsageHistory
from app.services.qrcode_service import qrcode_service
from app.services.export_service import export_service
import json

bp = Blueprint("web", __name__)


@bp.route("/")
def index():
    """Page d'accueil"""
    # Statistiques rapides
    total_spools = Spool.query.count()
    low_stock = Spool.query.filter(
        Spool.current_weight < Spool.low_stock_threshold
    ).count()
    total_brands = Brand.query.count()

    recent_spools = Spool.query.order_by(Spool.created_at.desc()).limit(5).all()

    return render_template(
        "index.html",
        total_spools=total_spools,
        low_stock=low_stock,
        total_brands=total_brands,
        recent_spools=recent_spools,
    )


# =============== BOBINES (SPOOLS) ===============


@bp.route("/spools")
def spools_list():
    """Liste des bobines avec filtres et recherche"""
    page = request.args.get("page", 1, type=int)
    per_page = 20

    # Filtres
    brand_filter = request.args.get("brand", type=int)
    type_filter = request.args.get("type", type=int)
    color_filter = request.args.get("color", type=int)
    low_stock_only = request.args.get("low_stock", type=bool)

    query = Spool.query

    if brand_filter:
        query = query.filter_by(brand_id=brand_filter)
    if type_filter:
        query = query.filter_by(filament_type_id=type_filter)
    if color_filter:
        query = query.filter_by(color_id=color_filter)
    if low_stock_only:
        query = query.filter(Spool.current_weight < Spool.low_stock_threshold)

    spools = query.order_by(Spool.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    # Données pour les filtres
    brands = Brand.query.order_by(Brand.name).all()
    filament_types = FilamentType.query.order_by(FilamentType.name).all()
    colors = Color.query.order_by(Color.name).all()

    return render_template(
        "spools/list.html",
        spools=spools,
        brands=brands,
        filament_types=filament_types,
        colors=colors,
    )


@bp.route("/spools/new", methods=["GET", "POST"])
def spool_new():
    """Créer une nouvelle bobine"""
    if request.method == "POST":
        try:
            spool = Spool(
                brand_id=request.form.get("brand_id", type=int),
                filament_type_id=request.form.get("filament_type_id", type=int),
                color_id=request.form.get("color_id", type=int),
                diameter=request.form.get("diameter", type=float),
                initial_weight=request.form.get("initial_weight", type=float),
                current_weight=request.form.get("current_weight", type=float),
                low_stock_threshold=request.form.get(
                    "low_stock_threshold", 200, type=float
                ),
                purchase_date=request.form.get("purchase_date"),
                purchase_price=request.form.get("purchase_price", type=float),
                storage_location=request.form.get("storage_location"),
                notes=request.form.get("notes"),
            )

            db.session.add(spool)
            db.session.commit()

            # Générer le QR code pour la bobine
            qrcode_service.generate_qrcode_for_spool(spool.id)

            flash("Bobine créée avec succès !", "success")
            return redirect(url_for("web.spool_detail", spool_id=spool.id))

        except Exception as e:
            db.session.rollback()
            flash(f"Erreur lors de la création: {str(e)}", "error")

    # GET: afficher le formulaire
    brands = Brand.query.order_by(Brand.name).all()
    filament_types = FilamentType.query.order_by(FilamentType.name).all()
    colors = Color.query.order_by(Color.name).all()

    return render_template(
        "spools/form.html",
        brands=brands,
        filament_types=filament_types,
        colors=colors,
    )


@bp.route("/spools/<int:spool_id>")
def spool_detail(spool_id):
    """Détail d'une bobine"""
    spool = Spool.query.get_or_404(spool_id)

    # Historique d'utilisation
    usage_history = (
        UsageHistory.query.filter_by(spool_id=spool_id)
        .order_by(UsageHistory.usage_date.desc())
        .all()
    )

    return render_template(
        "spools/detail.html", spool=spool, usage_history=usage_history
    )


@bp.route("/spools/<int:spool_id>/edit", methods=["GET", "POST"])
def spool_edit(spool_id):
    """Modifier une bobine"""
    spool = Spool.query.get_or_404(spool_id)

    if request.method == "POST":
        try:
            from datetime import datetime

            spool.brand_id = request.form.get("brand_id", type=int)
            spool.filament_type_id = request.form.get("filament_type_id", type=int)
            spool.color_id = request.form.get("color_id", type=int)
            spool.diameter = request.form.get("diameter", type=float)
            spool.initial_weight = request.form.get("initial_weight", type=float)
            spool.current_weight = request.form.get("current_weight", type=float)
            spool.low_stock_threshold = request.form.get(
                "low_stock_threshold", type=float
            )

            # Convertir la date string en objet date Python
            purchase_date_str = request.form.get("purchase_date")
            if purchase_date_str:
                spool.purchase_date = datetime.strptime(
                    purchase_date_str, "%Y-%m-%d"
                ).date()
            else:
                spool.purchase_date = None

            spool.purchase_price = request.form.get("purchase_price", type=float)
            spool.storage_location = request.form.get("storage_location")
            spool.notes = request.form.get("notes")

            db.session.commit()

            flash("Bobine mise à jour avec succès !", "success")
            return redirect(url_for("web.spool_detail", spool_id=spool.id))

        except Exception as e:
            db.session.rollback()
            flash(f"Erreur lors de la mise à jour: {str(e)}", "error")

    # GET: afficher le formulaire
    brands = Brand.query.order_by(Brand.name).all()
    filament_types = FilamentType.query.order_by(FilamentType.name).all()
    colors = Color.query.order_by(Color.name).all()

    return render_template(
        "spools/form.html",
        spool=spool,
        brands=brands,
        filament_types=filament_types,
        colors=colors,
    )


@bp.route("/spools/<int:spool_id>/delete", methods=["POST"])
def spool_delete(spool_id):
    """Supprimer une bobine"""
    spool = Spool.query.get_or_404(spool_id)

    try:
        # Supprimer le QR code associé
        qrcode_service.delete_qrcode_for_spool(spool_id)

        db.session.delete(spool)
        db.session.commit()
        flash("Bobine supprimée avec succès !", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur lors de la suppression: {str(e)}", "error")

    return redirect(url_for("web.spools_list"))


@bp.route("/spools/<int:spool_id>/qrcode/regenerate", methods=["POST"])
def spool_regenerate_qrcode(spool_id):
    """Régénérer le QR code d'une bobine"""
    spool = Spool.query.get_or_404(spool_id)

    try:
        qrcode_path = qrcode_service.generate_qrcode_for_spool(spool_id)
        if qrcode_path:
            return jsonify({"success": True, "qrcode_path": qrcode_path})
        else:
            return jsonify(
                {"success": False, "error": "Erreur lors de la génération"}
            ), 500
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@bp.route("/spools/<int:spool_id>/usage", methods=["POST"])
def spool_add_usage(spool_id):
    """Enregistrer une utilisation"""
    spool = Spool.query.get_or_404(spool_id)

    try:
        weight_used = request.form.get("weight_used", type=float)
        project_name = request.form.get("project_name")
        notes = request.form.get("notes")

        # Créer l'enregistrement d'utilisation
        usage = UsageHistory(
            spool_id=spool_id,
            weight_used=weight_used,
            project_name=project_name,
            notes=notes,
        )

        # Mettre à jour le poids courant
        spool.current_weight = max(0, spool.current_weight - weight_used)

        db.session.add(usage)
        db.session.commit()

        flash("Utilisation enregistrée avec succès !", "success")

    except Exception as e:
        db.session.rollback()
        flash(f"Erreur lors de l'enregistrement: {str(e)}", "error")

    return redirect(url_for("web.spool_detail", spool_id=spool_id))


# =============== CATALOGUE (BRANDS, TYPES, COLORS) ===============


@bp.route("/catalog")
def catalog():
    """Page du catalogue (marques, types, couleurs)"""
    brands = Brand.query.order_by(Brand.name).all()
    filament_types = FilamentType.query.order_by(FilamentType.name).all()
    colors = Color.query.order_by(Color.name).all()

    return render_template(
        "catalog/index.html",
        brands=brands,
        filament_types=filament_types,
        colors=colors,
    )


# MARQUES


@bp.route("/catalog/brands/new", methods=["POST"])
def brand_new():
    """Créer une nouvelle marque"""
    try:
        brand = Brand(
            name=request.form.get("name"),
            website=request.form.get("website"),
        )
        db.session.add(brand)
        db.session.commit()
        flash("Marque créée avec succès !", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur: {str(e)}", "error")

    return redirect(url_for("web.catalog"))


@bp.route("/catalog/brands/<int:brand_id>/edit", methods=["POST"])
def brand_edit(brand_id):
    """Modifier une marque"""
    brand = Brand.query.get_or_404(brand_id)

    try:
        brand.name = request.form.get("name")
        brand.website = request.form.get("website")
        db.session.commit()
        flash("Marque mise à jour !", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur: {str(e)}", "error")

    return redirect(url_for("web.catalog"))


@bp.route("/catalog/brands/<int:brand_id>/delete", methods=["POST"])
def brand_delete(brand_id):
    """Supprimer une marque"""
    brand = Brand.query.get_or_404(brand_id)

    try:
        db.session.delete(brand)
        db.session.commit()
        flash("Marque supprimée !", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur: {str(e)}", "error")

    return redirect(url_for("web.catalog"))


# TYPES DE FILAMENT


@bp.route("/catalog/types/new", methods=["POST"])
def filament_type_new():
    """Créer un nouveau type"""
    try:
        filament_type = FilamentType(
            name=request.form.get("name"),
            description=request.form.get("description"),
            print_temp_min=request.form.get("print_temp_min", type=int),
            print_temp_max=request.form.get("print_temp_max", type=int),
            bed_temp=request.form.get("bed_temp", type=int),
        )
        db.session.add(filament_type)
        db.session.commit()
        flash("Type créé avec succès !", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur: {str(e)}", "error")

    return redirect(url_for("web.catalog"))


@bp.route("/catalog/types/<int:type_id>/edit", methods=["POST"])
def filament_type_edit(type_id):
    """Modifier un type"""
    filament_type = FilamentType.query.get_or_404(type_id)

    try:
        filament_type.name = request.form.get("name")
        filament_type.description = request.form.get("description")
        filament_type.print_temp_min = request.form.get("print_temp_min", type=int)
        filament_type.print_temp_max = request.form.get("print_temp_max", type=int)
        filament_type.bed_temp = request.form.get("bed_temp", type=int)
        db.session.commit()
        flash("Type mis à jour !", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur: {str(e)}", "error")

    return redirect(url_for("web.catalog"))


@bp.route("/catalog/types/<int:type_id>/delete", methods=["POST"])
def filament_type_delete(type_id):
    """Supprimer un type"""
    filament_type = FilamentType.query.get_or_404(type_id)

    try:
        db.session.delete(filament_type)
        db.session.commit()
        flash("Type supprimé !", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur: {str(e)}", "error")

    return redirect(url_for("web.catalog"))


# COULEURS


@bp.route("/catalog/colors/new", methods=["POST"])
def color_new():
    """Créer une nouvelle couleur"""
    try:
        color = Color(
            name=request.form.get("name"), hex_code=request.form.get("hex_code")
        )
        db.session.add(color)
        db.session.commit()
        flash("Couleur créée avec succès !", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur: {str(e)}", "error")

    return redirect(url_for("web.catalog"))


@bp.route("/catalog/colors/<int:color_id>/edit", methods=["POST"])
def color_edit(color_id):
    """Modifier une couleur"""
    color = Color.query.get_or_404(color_id)

    try:
        color.name = request.form.get("name")
        color.hex_code = request.form.get("hex_code")
        db.session.commit()
        flash("Couleur mise à jour !", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur: {str(e)}", "error")

    return redirect(url_for("web.catalog"))


@bp.route("/catalog/colors/<int:color_id>/delete", methods=["POST"])
def color_delete(color_id):
    """Supprimer une couleur"""
    color = Color.query.get_or_404(color_id)

    try:
        db.session.delete(color)
        db.session.commit()
        flash("Couleur supprimée !", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Erreur: {str(e)}", "error")

    return redirect(url_for("web.catalog"))


# =============== DASHBOARD ===============


@bp.route("/dashboard")
def dashboard():
    """Dashboard avec statistiques"""
    # Statistiques globales
    stats = {
        "total_spools": Spool.query.count(),
        "low_stock": Spool.query.filter(
            Spool.current_weight < Spool.low_stock_threshold
        ).count(),
        "total_brands": Brand.query.count(),
        "total_types": FilamentType.query.count(),
        "total_colors": Color.query.count(),
    }

    # Total du poids de filament
    total_weight_query = db.session.query(db.func.sum(Spool.current_weight)).scalar()
    stats["total_weight"] = total_weight_query or 0

    # Valeur totale du stock
    total_value_query = (
        db.session.query(db.func.sum(Spool.purchase_price))
        .filter(Spool.purchase_price.isnot(None))
        .scalar()
    )
    stats["total_value"] = total_value_query or 0

    # Bobines par marque
    spools_by_brand = (
        db.session.query(Brand.name, db.func.count(Spool.id))
        .join(Spool)
        .group_by(Brand.name)
        .all()
    )

    # Bobines par type
    spools_by_type = (
        db.session.query(FilamentType.name, db.func.count(Spool.id))
        .join(Spool)
        .group_by(FilamentType.name)
        .all()
    )

    # Alertes stock bas
    low_stock_spools = (
        Spool.query.filter(Spool.current_weight < Spool.low_stock_threshold)
        .order_by(Spool.current_weight)
        .limit(10)
        .all()
    )

    # Couleurs par matériau (pour visualisation avec statistiques)
    colors_by_material = {}
    filament_types = FilamentType.query.all()
    for ftype in filament_types:
        # Récupérer toutes les couleurs uniques utilisées pour ce type de filament
        colors = (
            db.session.query(Color)
            .join(Spool)
            .filter(Spool.filament_type_id == ftype.id)
            .distinct()
            .order_by(Color.name)
            .all()
        )
        if colors:  # Seulement si des couleurs existent pour ce type
            # Enrichir chaque couleur avec le nombre de bobines et les pourcentages
            color_stats = []
            for color in colors:
                spools = Spool.query.filter(
                    Spool.filament_type_id == ftype.id, Spool.color_id == color.id
                ).all()

                spool_count = len(spools)
                # Si une seule bobine et pas à 100%, calculer le pourcentage
                percentage = None
                if spool_count == 1:
                    spool = spools[0]
                    if spool.initial_weight > 0:
                        pct = (spool.current_weight / spool.initial_weight) * 100
                        if pct < 100:
                            percentage = int(round(pct))

                color_stats.append(
                    {"color": color, "count": spool_count, "percentage": percentage}
                )

            colors_by_material[ftype.name] = color_stats

    return render_template(
        "dashboard.html",
        stats=stats,
        spools_by_brand=spools_by_brand,
        spools_by_type=spools_by_type,
        low_stock_spools=low_stock_spools,
        colors_by_material=colors_by_material,
    )


# =============== EXPORTS ===============


@bp.route("/export/spools/csv")
def export_spools_csv():
    """Exporter toutes les bobines en CSV"""
    spools = Spool.query.order_by(Spool.created_at.desc()).all()

    csv_data = export_service.export_spools_to_csv(spools)

    # Créer la réponse avec les bonnes en-têtes
    output = Response(
        csv_data.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=filamentstock_bobines_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        },
    )

    return output


@bp.route("/export/spools/json")
def export_spools_json():
    """Exporter toutes les bobines en JSON"""
    spools = Spool.query.order_by(Spool.created_at.desc()).all()

    json_data = export_service.export_spools_to_json(spools)

    # Créer la réponse avec les bonnes en-têtes
    output = Response(
        json.dumps(json_data, indent=2, ensure_ascii=False),
        mimetype="application/json",
        headers={
            "Content-Disposition": f"attachment; filename=filamentstock_bobines_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        },
    )

    return output


@bp.route("/export/usage/csv")
def export_usage_csv():
    """Exporter l'historique d'utilisation en CSV"""
    usage_history = UsageHistory.query.order_by(UsageHistory.usage_date.desc()).all()

    csv_data = export_service.export_usage_history_to_csv(usage_history)

    # Créer la réponse avec les bonnes en-têtes
    output = Response(
        csv_data.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=filamentstock_utilisation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        },
    )

    return output


@bp.route("/export/catalog/json")
def export_catalog_json():
    """Exporter le catalogue complet en JSON"""
    brands = Brand.query.order_by(Brand.name).all()
    filament_types = FilamentType.query.order_by(FilamentType.name).all()
    colors = Color.query.order_by(Color.name).all()

    json_data = export_service.export_catalog_to_json(brands, filament_types, colors)

    # Créer la réponse avec les bonnes en-têtes
    output = Response(
        json.dumps(json_data, indent=2, ensure_ascii=False),
        mimetype="application/json",
        headers={
            "Content-Disposition": f"attachment; filename=filamentstock_catalogue_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        },
    )

    return output


# =============== ALERTES STOCK BAS ===============


@bp.route("/alerts/low-stock")
def low_stock_alerts():
    """Page dédiée aux alertes de stock bas"""
    # Bobines avec stock bas
    low_stock_spools = (
        Spool.query.filter(Spool.current_weight < Spool.low_stock_threshold)
        .order_by(Spool.current_weight)
        .all()
    )

    # Statistiques
    total_low_stock = len(low_stock_spools)
    critical_stock = sum(
        1 for s in low_stock_spools if s.current_weight < s.low_stock_threshold / 2
    )

    return render_template(
        "alerts/low_stock.html",
        low_stock_spools=low_stock_spools,
        total_low_stock=total_low_stock,
        critical_stock=critical_stock,
    )

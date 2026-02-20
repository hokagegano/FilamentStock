"""
Routes pour la gestion des imprimantes 3D et systèmes AMS (Automatic Material System).
Gère l'assignation des bobines aux emplacements AMS et la synchronisation avec Home Assistant.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import db
from app.models import Printer, AMS, AMSSlot, AMSHistory, Spool
from app.services.homeassistant_service import homeassistant_service
from app.scheduler import trigger_ams_sync_now
from datetime import datetime
from sqlalchemy import desc

ams_bp = Blueprint("ams", __name__)


# ============================================================================
# ROUTES WEB (HTML)
# ============================================================================


@ams_bp.route("/ams")
def overview():
    """
    Vue d'ensemble de tous les AMS avec leur état en temps réel.
    Affiche une grille visuelle de toutes les imprimantes et leurs slots AMS.
    """
    from sqlalchemy.orm import joinedload

    printers = (
        Printer.query.filter_by(is_active=True)
        .options(
            joinedload(Printer.ams_units)
            .joinedload(AMS.slots)
            .joinedload(AMSSlot.spool)
            .joinedload(Spool.brand)
        )
        .options(
            joinedload(Printer.ams_units)
            .joinedload(AMS.slots)
            .joinedload(AMSSlot.spool)
            .joinedload(Spool.color)
        )
        .options(
            joinedload(Printer.ams_units)
            .joinedload(AMS.slots)
            .joinedload(AMSSlot.spool)
            .joinedload(Spool.filament_type)
        )
        .order_by(Printer.name)
        .all()
    )

    # Préparer les statistiques globales
    total_slots = AMSSlot.query.count()
    loaded_slots = AMSSlot.query.filter(AMSSlot.spool_id.isnot(None)).count()
    active_printers = Printer.query.filter_by(is_active=True).count()

    stats = {
        "total_slots": total_slots,
        "loaded_slots": loaded_slots,
        "empty_slots": total_slots - loaded_slots,
        "active_printers": active_printers,
    }

    return render_template("ams/overview.html", printers=printers, stats=stats)


@ams_bp.route("/ams/printer/<int:printer_id>")
def printer_detail(printer_id):
    """
    Vue détaillée d'une imprimante spécifique avec tous ses AMS.
    Permet le chargement/déchargement de bobines.
    """
    from sqlalchemy.orm import joinedload
    from app.models import Brand, Color, FilamentType

    printer = (
        Printer.query.options(
            joinedload(Printer.ams_units)
            .joinedload(AMS.slots)
            .joinedload(AMSSlot.spool)
            .joinedload(Spool.brand)
        )
        .options(
            joinedload(Printer.ams_units)
            .joinedload(AMS.slots)
            .joinedload(AMSSlot.spool)
            .joinedload(Spool.color)
        )
        .options(
            joinedload(Printer.ams_units)
            .joinedload(AMS.slots)
            .joinedload(AMSSlot.spool)
            .joinedload(Spool.filament_type)
        )
        .filter_by(id=printer_id)
        .first_or_404()
    )

    # Récupérer toutes les bobines disponibles (non chargées dans un AMS)
    available_spools = (
        Spool.query.filter(
            ~Spool.id.in_(
                db.session.query(AMSSlot.spool_id).filter(AMSSlot.spool_id.isnot(None))
            )
        )
        .options(joinedload(Spool.brand))
        .options(joinedload(Spool.color))
        .options(joinedload(Spool.filament_type))
        .order_by(Spool.brand_id, Spool.color_id)
        .all()
    )

    return render_template(
        "ams/printer_detail.html", printer=printer, available_spools=available_spools
    )


@ams_bp.route("/ams/slot/<int:slot_id>/load", methods=["POST"])
def load_spool(slot_id):
    """
    Charge une bobine dans un emplacement AMS spécifique.
    """
    slot = AMSSlot.query.get_or_404(slot_id)
    spool_id = request.form.get("spool_id", type=int)

    if not spool_id:
        flash("Veuillez sélectionner une bobine.", "error")
        return redirect(request.referrer or url_for("ams.overview"))

    spool = Spool.query.get_or_404(spool_id)

    # Vérifier que la bobine n'est pas déjà chargée ailleurs
    existing_slot = AMSSlot.query.filter_by(spool_id=spool_id).first()
    if existing_slot:
        flash(
            f"Cette bobine est déjà chargée dans {existing_slot.ams.printer.name} - AMS {existing_slot.ams.name} - Slot {existing_slot.slot_number}.",
            "error",
        )
        return redirect(request.referrer or url_for("ams.overview"))

    # Vérifier que le slot est vide
    if slot.spool_id:
        flash(
            f"Ce slot contient déjà une bobine. Veuillez d'abord la retirer.", "error"
        )
        return redirect(request.referrer or url_for("ams.overview"))

    # Charger la bobine
    slot.spool_id = spool_id
    slot.loaded_at = datetime.utcnow()
    slot.last_synced_at = None  # Sera mis à jour lors de la prochaine synchro

    # Créer une entrée d'historique
    history = AMSHistory(
        ams_slot_id=slot.id,
        spool_id=spool_id,
        action="loaded",
        weight_before=None,
        weight_after=spool.current_weight,
        loaded_at=slot.loaded_at,
    )

    db.session.add(history)
    db.session.commit()

    flash(
        f'Bobine "{spool.brand.name} - {spool.color.name}" chargée avec succès dans le slot {slot.slot_number}.',
        "success",
    )
    return redirect(request.referrer or url_for("ams.overview"))


@ams_bp.route("/ams/slot/<int:slot_id>/unload", methods=["POST"])
def unload_spool(slot_id):
    """
    Décharge une bobine d'un emplacement AMS.
    Marque la bobine comme "retirée" avec historique complet.
    """
    slot = AMSSlot.query.get_or_404(slot_id)

    if not slot.spool_id:
        flash("Ce slot est déjà vide.", "error")
        return redirect(request.referrer or url_for("ams.overview"))

    spool = slot.spool
    weight_before = spool.current_weight

    # Mettre à jour l'historique en cours
    active_history = AMSHistory.query.filter_by(
        ams_slot_id=slot.id, spool_id=slot.spool_id, unloaded_at=None
    ).first()

    if active_history:
        active_history.unloaded_at = datetime.utcnow()
        active_history.weight_after = weight_before
        active_history.action = "unloaded"

        # Calculer la consommation
        if active_history.weight_before:
            active_history.weight_used = active_history.weight_before - weight_before

    # Vider le slot
    slot.spool_id = None
    slot.loaded_at = None

    db.session.commit()

    flash(f"Bobine retirée avec succès du slot {slot.slot_number}.", "success")
    return redirect(request.referrer or url_for("ams.overview"))


@ams_bp.route("/ams/history")
def history():
    """
    Affiche l'historique complet d'utilisation des AMS.
    Permet de voir toutes les bobines qui ont été chargées/déchargées.
    """
    page = request.args.get("page", 1, type=int)
    per_page = 50

    # Filtres optionnels
    printer_id = request.args.get("printer_id", type=int)
    spool_id = request.args.get("spool_id", type=int)

    query = AMSHistory.query

    if printer_id:
        query = query.join(AMSSlot).join(AMS).filter(AMS.printer_id == printer_id)

    if spool_id:
        query = query.filter(AMSHistory.spool_id == spool_id)

    history_entries = query.order_by(desc(AMSHistory.loaded_at)).paginate(
        page=page, per_page=per_page, error_out=False
    )

    # Récupérer les imprimantes pour le filtre
    printers = Printer.query.filter_by(is_active=True).order_by(Printer.name).all()

    return render_template(
        "ams/history.html",
        history_entries=history_entries,
        printers=printers,
        selected_printer_id=printer_id,
        selected_spool_id=spool_id,
    )


# ============================================================================
# ROUTES GESTION IMPRIMANTES
# ============================================================================


@ams_bp.route("/ams/printers")
def printers_list():
    """Liste toutes les imprimantes configurées."""
    from sqlalchemy.orm import joinedload

    printers = (
        Printer.query.options(joinedload(Printer.ams_units).joinedload(AMS.slots))
        .order_by(Printer.name)
        .all()
    )
    return render_template("ams/printers.html", printers=printers)


@ams_bp.route("/ams/printer/add", methods=["GET", "POST"])
def add_printer():
    """Ajoute une nouvelle imprimante."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        model = request.form.get("model", "").strip()
        ha_entity_prefix = request.form.get("ha_entity_prefix", "").strip()

        if not name:
            flash("Le nom de l'imprimante est requis.", "error")
            return redirect(url_for("ams.add_printer"))

        printer = Printer(
            name=name,
            model=model or None,
            ha_entity_prefix=ha_entity_prefix or None,
            is_active=True,
        )

        db.session.add(printer)
        db.session.commit()

        flash(f'Imprimante "{name}" ajoutée avec succès.', "success")
        return redirect(url_for("ams.printers_list"))

    return render_template("ams/printer_form.html")


@ams_bp.route("/ams/printer/<int:printer_id>/edit", methods=["GET", "POST"])
def edit_printer(printer_id):
    """Modifie une imprimante existante."""
    printer = Printer.query.get_or_404(printer_id)

    if request.method == "POST":
        printer.name = request.form.get("name", "").strip()
        printer.model = request.form.get("model", "").strip() or None
        printer.ha_entity_prefix = (
            request.form.get("ha_entity_prefix", "").strip() or None
        )
        printer.is_active = request.form.get("is_active") == "on"

        if not printer.name:
            flash("Le nom de l'imprimante est requis.", "error")
            return redirect(url_for("ams.edit_printer", printer_id=printer_id))

        db.session.commit()

        flash(f'Imprimante "{printer.name}" mise à jour avec succès.', "success")
        return redirect(url_for("ams.printers_list"))

    return render_template("ams/printer_form.html", printer=printer)


@ams_bp.route("/ams/printer/<int:printer_id>/delete", methods=["POST"])
def delete_printer(printer_id):
    """Supprime une imprimante."""
    printer = Printer.query.get_or_404(printer_id)

    # Vérifier qu'il n'y a pas de bobines chargées
    loaded_slots = (
        AMSSlot.query.join(AMS)
        .filter(AMS.printer_id == printer_id, AMSSlot.spool_id.isnot(None))
        .count()
    )

    if loaded_slots > 0:
        flash(
            f'Impossible de supprimer l\'imprimante "{printer.name}" car elle contient {loaded_slots} bobine(s) chargée(s).',
            "error",
        )
        return redirect(url_for("ams.printers_list"))

    db.session.delete(printer)
    db.session.commit()

    flash(f'Imprimante "{printer.name}" supprimée avec succès.', "success")
    return redirect(url_for("ams.printers_list"))


# ============================================================================
# ROUTES API (JSON)
# ============================================================================


@ams_bp.route("/api/ams/status")
def api_status():
    """
    Retourne l'état actuel de tous les AMS en JSON.
    Utilisé pour les mises à jour en temps réel via AJAX.
    """
    printers = Printer.query.filter_by(is_active=True).all()

    data = {"printers": []}

    for printer in printers:
        printer_data = {
            "id": printer.id,
            "name": printer.name,
            "model": printer.model,
            "ams_units": [],
        }

        for ams in printer.ams_units:
            ams_data = {"id": ams.id, "name": ams.name, "slots": []}

            for slot in ams.slots:
                slot_data = {
                    "id": slot.id,
                    "slot_number": slot.slot_number,
                    "is_loaded": slot.spool_id is not None,
                    "ha_entity_id": slot.ha_entity_id,
                    "last_synced_at": slot.last_synced_at.isoformat()
                    if slot.last_synced_at
                    else None,
                    "spool": None,
                }

                if slot.spool:
                    slot_data["spool"] = {
                        "id": slot.spool.id,
                        "brand": slot.spool.brand.name,
                        "color": slot.spool.color.name,
                        "filament_type": slot.spool.filament_type.name,
                        "current_weight": slot.spool.current_weight,
                        "initial_weight": slot.spool.initial_weight,
                        "percentage_remaining": round(
                            (
                                slot.spool.current_weight
                                / slot.spool.initial_weight
                                * 100
                            ),
                            1,
                        )
                        if slot.spool.initial_weight > 0
                        else 0,
                    }

                ams_data["slots"].append(slot_data)

            printer_data["ams_units"].append(ams_data)

        data["printers"].append(printer_data)

    return jsonify(data)


@ams_bp.route("/api/ams/sync", methods=["POST"])
def api_sync():
    """
    Déclenche manuellement une synchronisation immédiate de tous les slots AMS.
    Retourne les résultats de la synchronisation en JSON.
    """
    try:
        sync_result = trigger_ams_sync_now()

        # Vérifier si la synchronisation a échoué
        if not sync_result.get("success", False):
            return jsonify(
                {
                    "success": False,
                    "message": sync_result.get("error", "Erreur de synchronisation"),
                }
            ), 500

        # Extraire les informations de résultat
        synced = sync_result.get("synced", 0)
        created = sync_result.get("created", 0)
        deactivated = sync_result.get("deactivated", 0)
        skipped = sync_result.get("skipped", 0)
        failed = sync_result.get("failed", 0)
        results = sync_result.get("results", [])

        # Construire le message
        message_parts = []
        if synced > 0:
            message_parts.append(f"{synced} mis à jour")
        if created > 0:
            message_parts.append(f"{created} créé(s)")
        if deactivated > 0:
            message_parts.append(f"{deactivated} désactivé(s)")
        if skipped > 0:
            message_parts.append(f"{skipped} ignoré(s)")
        if failed > 0:
            message_parts.append(f"{failed} erreur(s)")

        message = (
            f"Synchronisation terminée: {', '.join(message_parts)}"
            if message_parts
            else "Aucune synchronisation effectuée"
        )

        return jsonify(
            {
                "success": True,
                "message": message,
                "synced": synced,
                "created": created,
                "deactivated": deactivated,
                "skipped": skipped,
                "failed": failed,
                "results": results,
            }
        )

    except Exception as e:
        return jsonify(
            {
                "success": False,
                "message": f"Erreur lors de la synchronisation: {str(e)}",
            }
        ), 500


@ams_bp.route("/api/ams/slot/<int:slot_id>/sync", methods=["POST"])
def api_sync_slot(slot_id):
    """
    Synchronise un slot AMS spécifique avec Home Assistant.
    """
    slot = AMSSlot.query.get_or_404(slot_id)

    if not slot.spool_id:
        return jsonify(
            {"success": False, "message": "Ce slot ne contient pas de bobine."}
        ), 400

    try:
        result = homeassistant_service.sync_ams_slot(slot)
        return jsonify(result)

    except Exception as e:
        return jsonify(
            {
                "success": False,
                "message": f"Erreur lors de la synchronisation: {str(e)}",
            }
        ), 500


@ams_bp.route("/api/ams/slot/<int:slot_id>")
def api_slot_detail(slot_id):
    """Retourne les détails d'un slot AMS en JSON."""
    slot = AMSSlot.query.get_or_404(slot_id)

    data = {
        "id": slot.id,
        "slot_number": slot.slot_number,
        "ha_entity_id": slot.ha_entity_id,
        "loaded_at": slot.loaded_at.isoformat() if slot.loaded_at else None,
        "last_synced_at": slot.last_synced_at.isoformat()
        if slot.last_synced_at
        else None,
        "ams": {
            "id": slot.ams.id,
            "name": slot.ams.name,
            "printer": {
                "id": slot.ams.printer.id,
                "name": slot.ams.printer.name,
                "model": slot.ams.printer.model,
            },
        },
        "spool": None,
    }

    if slot.spool:
        data["spool"] = {
            "id": slot.spool.id,
            "brand": slot.spool.brand.name,
            "color": slot.spool.color.name,
            "filament_type": slot.spool.filament_type.name,
            "current_weight": slot.spool.current_weight,
            "initial_weight": slot.spool.initial_weight,
        }

    return jsonify(data)

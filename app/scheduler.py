"""
Scheduler pour les tâches périodiques de l'application FilamentStock.
Gère la synchronisation automatique des AMS avec Home Assistant.
"""

from flask import current_app
from flask_apscheduler import APScheduler
from app import db
from app.services.homeassistant_service import homeassistant_service

# Initialisation du scheduler
scheduler = APScheduler()


def sync_ams_job():
    """
    Job de synchronisation périodique des slots AMS avec Home Assistant.
    Cette fonction est appelée automatiquement selon l'intervalle configuré.
    """
    try:
        current_app.logger.info(
            "[AMS Sync] Démarrage de la synchronisation automatique des AMS"
        )

        # Appel du service Home Assistant pour synchroniser tous les slots
        # Utilise la fonction avec découverte automatique des nouvelles bobines
        sync_result = homeassistant_service.sync_all_slots_with_discovery()

        # Vérifier si la synchronisation a réussi
        if not sync_result.get("success", False):
            error_msg = sync_result.get("error", "Unknown error")
            current_app.logger.error(
                f"[AMS Sync] Échec de la synchronisation: {error_msg}"
            )
            return sync_result

        # Extraire les résultats détaillés
        results = sync_result.get("results", [])
        synced = sync_result.get("synced", 0)
        created = sync_result.get("created", 0)
        deactivated = sync_result.get("deactivated", 0)
        skipped = sync_result.get("skipped", 0)
        failed = sync_result.get("failed", 0)

        # Log du résultat
        if failed == 0:
            current_app.logger.info(
                f"[AMS Sync] Synchronisation terminée avec succès: "
                f"{synced} mis à jour, {created} créés, {deactivated} désactivés, {skipped} ignorés"
            )
        else:
            current_app.logger.warning(
                f"[AMS Sync] Synchronisation terminée avec erreurs: "
                f"{synced} mis à jour, {created} créés, {deactivated} désactivés, {skipped} ignorés, {failed} erreurs"
            )

            # Log des erreurs spécifiques
            for result in results:
                if not result.get("success", False):
                    current_app.logger.error(
                        f"[AMS Sync] Erreur pour slot {result.get('slot_id')}: {result.get('error', 'Unknown error')}"
                    )

        return sync_result

    except Exception as e:
        current_app.logger.error(
            f"[AMS Sync] Erreur critique lors de la synchronisation: {str(e)}"
        )
        return {
            "success": False,
            "error": str(e),
            "synced": 0,
            "created": 0,
            "deactivated": 0,
            "skipped": 0,
            "failed": 0,
        }


def init_scheduler(app):
    """
    Initialise et configure le scheduler avec l'application Flask.

    Args:
        app: Instance de l'application Flask
    """
    # Configuration du scheduler
    app.config["SCHEDULER_API_ENABLED"] = True
    app.config["SCHEDULER_TIMEZONE"] = "Europe/Paris"  # Ajustez selon votre timezone

    # Initialisation avec l'app
    scheduler.init_app(app)

    # Vérifier si la synchronisation AMS est activée
    if app.config.get("AMS_SYNC_ENABLED", False):
        sync_interval = app.config.get("AMS_SYNC_INTERVAL", 600)  # Default: 10 minutes

        # Ajouter le job de synchronisation
        scheduler.add_job(
            id="sync_ams_slots",
            func=sync_ams_job,
            trigger="interval",
            seconds=sync_interval,
            max_instances=1,  # Empêche les exécutions simultanées
            replace_existing=True,
        )

        app.logger.info(
            f"[Scheduler] Job de synchronisation AMS configuré: "
            f"intervalle de {sync_interval} secondes ({sync_interval // 60} minutes)"
        )
    else:
        app.logger.info(
            "[Scheduler] Synchronisation AMS désactivée (AMS_SYNC_ENABLED=false)"
        )

    # Démarrer le scheduler
    scheduler.start()
    app.logger.info("[Scheduler] Scheduler démarré avec succès")


def get_scheduler():
    """
    Retourne l'instance du scheduler pour un accès externe.
    Utile pour déclencher manuellement des jobs ou obtenir leur statut.

    Returns:
        APScheduler: Instance du scheduler
    """
    return scheduler


def trigger_ams_sync_now():
    """
    Déclenche manuellement une synchronisation AMS immédiate.
    Utile pour les appels API ou les actions utilisateur.

    Returns:
        dict: Résultats de la synchronisation
    """
    # Si on est déjà dans un contexte Flask (ex: requête HTTP), utiliser current_app
    from flask import has_request_context

    if has_request_context() or current_app:
        # Déjà dans un contexte Flask
        return sync_ams_job()
    else:
        # Créer un contexte Flask si nécessaire (ex: appel externe)
        if scheduler.app:
            with scheduler.app.app_context():
                return sync_ams_job()
        else:
            return {
                "success": False,
                "error": "Scheduler not initialized",
                "synced": 0,
                "failed": 0,
            }

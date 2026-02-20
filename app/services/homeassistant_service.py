"""
Service Home Assistant - Gestion de la connexion et synchronisation avec Home Assistant
"""

import logging
import requests
from datetime import datetime
from flask import current_app

logger = logging.getLogger(__name__)


class HomeAssistantService:
    """Service pour interagir avec l'API Home Assistant"""

    def __init__(self):
        self.base_url = None
        self.token = None
        self.timeout = 10
        self.headers = {}
        self._session = None

    def init_app(self, app):
        """Initialiser le service avec la configuration Flask"""
        self.base_url = app.config.get("HA_BASE_URL")
        self.token = app.config.get("HA_TOKEN")
        self.timeout = app.config.get("HA_TIMEOUT", 10)

        if self.token:
            self.headers = {
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
            }

        # Créer une session réutilisable
        self._session = requests.Session()
        self._session.headers.update(self.headers)

        logger.info(f"HomeAssistantService initialized with base_url: {self.base_url}")

    def is_configured(self):
        """Vérifie si le service est configuré"""
        return self.base_url is not None and self.token is not None

    def test_connection(self):
        """Tester la connexion à Home Assistant"""
        if not self.is_configured():
            return {"success": False, "error": "Service not configured"}

        try:
            url = f"{self.base_url}/api/"
            response = self._session.get(url, timeout=self.timeout)
            response.raise_for_status()

            data = response.json()
            return {
                "success": True,
                "message": data.get("message", "API running"),
            }

        except requests.exceptions.ConnectionError:
            logger.error(f"Connection error to Home Assistant at {self.base_url}")
            return {
                "success": False,
                "error": "Connection failed - Home Assistant unreachable",
            }
        except requests.exceptions.Timeout:
            logger.error(f"Timeout connecting to Home Assistant")
            return {"success": False, "error": "Connection timeout"}
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error from Home Assistant: {e}")
            return {
                "success": False,
                "error": f"HTTP {e.response.status_code}: {e.response.reason}",
            }
        except Exception as e:
            logger.error(f"Unexpected error testing HA connection: {e}")
            return {"success": False, "error": str(e)}

    def get_entity_state(self, entity_id):
        """
        Récupérer l'état d'une entité Home Assistant

        Args:
            entity_id: ID de l'entité (ex: sensor.p1p_ams_1_slot_1_remaining)

        Returns:
            dict: {
                "success": bool,
                "entity_id": str,
                "state": str,
                "attributes": dict,
                "last_updated": str,
                "error": str (si échec)
            }
        """
        if not self.is_configured():
            return {"success": False, "error": "Service not configured"}

        try:
            url = f"{self.base_url}/api/states/{entity_id}"
            response = self._session.get(url, timeout=self.timeout)
            response.raise_for_status()

            data = response.json()

            return {
                "success": True,
                "entity_id": entity_id,
                "state": data.get("state"),
                "attributes": data.get("attributes", {}),
                "last_updated": data.get("last_updated"),
                "last_changed": data.get("last_changed"),
            }

        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                logger.warning(f"Entity not found: {entity_id}")
                return {
                    "success": False,
                    "entity_id": entity_id,
                    "error": "Entity not found",
                }
            logger.error(f"HTTP error getting entity {entity_id}: {e}")
            return {
                "success": False,
                "entity_id": entity_id,
                "error": f"HTTP {e.response.status_code}",
            }
        except requests.exceptions.ConnectionError:
            logger.error(f"Connection error getting entity {entity_id}")
            return {
                "success": False,
                "entity_id": entity_id,
                "error": "Connection failed",
            }
        except Exception as e:
            logger.error(f"Unexpected error getting entity {entity_id}: {e}")
            return {"success": False, "entity_id": entity_id, "error": str(e)}

    def get_multiple_entities(self, entity_ids):
        """
        Récupérer plusieurs entités en une seule requête

        Args:
            entity_ids: Liste d'entity_id

        Returns:
            dict: {entity_id: result_dict}
        """
        results = {}
        for entity_id in entity_ids:
            results[entity_id] = self.get_entity_state(entity_id)
        return results

    def parse_weight_value(self, state_value, attributes=None):
        """
        Parser la valeur de poids depuis l'état HA

        Args:
            state_value: Valeur de l'état (peut être str ou float)
            attributes: Attributs de l'entité (pour obtenir l'unité si nécessaire)

        Returns:
            float or None: Poids en grammes, ou None si invalide/indisponible
        """
        # Pour les entités Bambu Lab AMS tray, calculer le poids restant
        # à partir de tray_weight (poids total) et remain (pourcentage restant)
        if attributes and "tray_weight" in attributes and "remain" in attributes:
            try:
                tray_weight = float(attributes["tray_weight"])
                remain_percent = float(attributes["remain"])

                # Si remain est -1, le tray est vide
                if remain_percent < 0:
                    return None

                # Calculer le poids restant
                if tray_weight > 0:
                    remaining_weight = (tray_weight * remain_percent) / 100.0
                    return round(remaining_weight, 2)
            except (ValueError, TypeError) as e:
                logger.warning(f"Could not parse tray_weight/remain: {e}")

        # Fallback: essayer de lire depuis state (pour compatibilité avec d'autres types de capteurs)
        if (
            state_value is None
            or state_value == "unavailable"
            or state_value == "unknown"
        ):
            return None

        try:
            # Essayer de convertir en float directement
            weight = float(state_value)

            # Vérifier l'unité dans les attributs si disponible
            if attributes:
                unit = attributes.get("unit_of_measurement", "g")
                # Convertir en grammes si nécessaire
                if unit == "kg":
                    weight = weight * 1000
                elif unit == "lb":
                    weight = weight * 453.592  # livres vers grammes

            return round(weight, 2)

        except (ValueError, TypeError):
            logger.warning(f"Could not parse weight value: {state_value}")
            return None

        try:
            # Essayer de convertir en float directement
            weight = float(state_value)

            # Vérifier l'unité dans les attributs si disponible
            if attributes:
                unit = attributes.get("unit_of_measurement", "g")
                # Convertir en grammes si nécessaire
                if unit == "kg":
                    weight = weight * 1000
                elif unit == "lb":
                    weight = weight * 453.592  # livres vers grammes

            return round(weight, 2)

        except (ValueError, TypeError):
            logger.warning(f"Could not parse weight value: {state_value}")
            return None

    def sync_ams_slot(self, ams_slot):
        """
        Synchroniser un slot AMS avec Home Assistant

        Args:
            ams_slot: Instance de AMSSlot

        Returns:
            dict: {
                "success": bool,
                "weight": float (en grammes),
                "timestamp": datetime,
                "error": str (si échec),
                "skipped": bool (si non synchronisable - ex: RFID non détecté)
            }
        """
        if not ams_slot.ha_entity_name:
            return {"success": False, "error": "No HA entity configured for this slot"}

        # Récupérer l'état de l'entité
        result = self.get_entity_state(ams_slot.ha_entity_name)

        if not result["success"]:
            return result

        attributes = result.get("attributes", {})
        state_value = result["state"]

        # Cas spécial Bambu Lab: vérifier si RFID non détecté
        if attributes and "remain" in attributes and "tray_weight" in attributes:
            remain = float(attributes.get("remain", 0))

            # RFID non détecté: remain = -1 et empty = false
            if remain < 0 and not attributes.get("empty", True):
                logger.info(
                    f"Slot {ams_slot.id}: RFID non détecté, synchronisation ignorée"
                )
                return {
                    "success": True,
                    "skipped": True,
                    "slot_id": ams_slot.id,
                    "message": "RFID non détecté - synchronisation ignorée",
                }

        # Parser le poids
        weight = self.parse_weight_value(state_value, attributes)

        if weight is None:
            return {
                "success": False,
                "error": f"Invalid weight value: {state_value}",
            }

        # Mettre à jour le slot
        from app import db

        ams_slot.last_sync_weight = weight
        ams_slot.last_sync_at = datetime.utcnow()

        # Mettre à jour le poids de la bobine si chargée
        if ams_slot.spool and ams_slot.is_active:
            old_weight = ams_slot.spool.current_weight
            ams_slot.spool.current_weight = weight

            # Logger la différence si significative
            weight_diff = abs(old_weight - weight)
            if weight_diff > current_app.config.get("AMS_WEIGHT_TOLERANCE", 5):
                logger.info(
                    f"Slot {ams_slot.id}: Weight updated from {old_weight}g to {weight}g "
                    f"(diff: {old_weight - weight:.1f}g)"
                )

        db.session.commit()

        return {
            "success": True,
            "slot_id": ams_slot.id,
            "weight": weight,
            "timestamp": ams_slot.last_sync_at,
        }

    def sync_all_active_slots(self):
        """
        Synchroniser tous les slots AMS actifs

        DEPRECATED: Utilisez sync_all_slots_with_discovery() à la place pour
        détecter et créer automatiquement les nouvelles bobines.

        Returns:
            dict: {
                "success": bool,
                "synced": int (nombre de slots synchronisés),
                "failed": int (nombre d'échecs),
                "results": list (détails par slot)
            }
        """
        from app.models import AMSSlot

        if not self.is_configured():
            return {
                "success": False,
                "error": "Home Assistant not configured",
                "synced": 0,
                "failed": 0,
            }

        # Récupérer tous les slots actifs avec entité HA configurée
        slots = AMSSlot.query.filter(
            AMSSlot.is_active == True, AMSSlot.ha_entity_name.isnot(None)
        ).all()

        if not slots:
            logger.info("No active AMS slots to synchronize")
            return {"success": True, "synced": 0, "failed": 0, "results": []}

        results = []
        synced = 0
        skipped = 0
        failed = 0

        for slot in slots:
            result = self.sync_ams_slot(slot)
            results.append(
                {"slot_id": slot.id, "slot_number": slot.slot_number, **result}
            )

            if result["success"]:
                if result.get("skipped", False):
                    skipped += 1
                else:
                    synced += 1
            else:
                failed += 1

        logger.info(
            f"AMS sync completed: {synced} synced, {skipped} skipped, {failed} failed"
        )

        return {
            "success": True,
            "synced": synced,
            "skipped": skipped,
            "failed": failed,
            "total": len(slots),
            "results": results,
        }

    def sync_all_slots_with_discovery(self):
        """
        Synchronise TOUS les slots AMS (actifs ou non) et crée automatiquement
        les bobines manquantes quand un nouveau filament est détecté dans HA.

        Cette fonction remplace sync_all_active_slots() et gère:
        - Mise à jour des bobines existantes
        - Création automatique de nouvelles bobines
        - Activation automatique des slots
        - Désactivation des slots vidés

        Returns:
            dict: {
                "success": bool,
                "synced": int (slots mis à jour),
                "created": int (nouvelles bobines créées),
                "deactivated": int (slots désactivés car vides),
                "skipped": int (RFID non détecté),
                "failed": int (erreurs),
                "results": list (détails par slot)
            }
        """
        from app.models import AMSSlot, Printer, Brand, FilamentType, Color, Spool
        from app import db

        if not self.is_configured():
            return {
                "success": False,
                "error": "Home Assistant not configured",
                "synced": 0,
                "created": 0,
                "deactivated": 0,
                "skipped": 0,
                "failed": 0,
            }

        # Récupérer TOUS les slots avec entité HA (actifs ou non)
        slots = AMSSlot.query.filter(AMSSlot.ha_entity_name.isnot(None)).all()

        if not slots:
            logger.info("No AMS slots with HA entities found")
            return {
                "success": True,
                "synced": 0,
                "created": 0,
                "deactivated": 0,
                "skipped": 0,
                "failed": 0,
                "results": [],
            }

        results = []
        synced = 0
        created = 0
        deactivated = 0
        skipped = 0
        failed = 0

        for slot in slots:
            try:
                # Récupérer l'état depuis HA
                ha_result = self.get_entity_state(slot.ha_entity_name)

                if not ha_result["success"]:
                    results.append(
                        {
                            "slot_id": slot.id,
                            "slot_number": slot.slot_number,
                            "success": False,
                            "error": ha_result.get("error", "Unknown HA error"),
                        }
                    )
                    failed += 1
                    continue

                attrs = ha_result.get("attributes", {})
                state = ha_result.get("state")
                is_empty = attrs.get("empty", True)
                remain = float(attrs.get("remain", -1))

                # Cas 1: Slot vide dans HA
                if is_empty or state == "Empty":
                    if slot.is_active:
                        # Désactiver le slot
                        slot.is_active = False
                        slot.spool_id = None
                        db.session.commit()
                        deactivated += 1
                        results.append(
                            {
                                "slot_id": slot.id,
                                "slot_number": slot.slot_number,
                                "success": True,
                                "action": "deactivated",
                                "message": "Slot vidé",
                            }
                        )
                    else:
                        results.append(
                            {
                                "slot_id": slot.id,
                                "slot_number": slot.slot_number,
                                "success": True,
                                "action": "unchanged",
                                "message": "Slot vide",
                            }
                        )
                    continue

                # Cas 2: RFID non détecté
                if remain < 0:
                    logger.info(
                        f"Slot {slot.id}: RFID non détecté, synchronisation ignorée"
                    )
                    skipped += 1
                    results.append(
                        {
                            "slot_id": slot.id,
                            "slot_number": slot.slot_number,
                            "success": True,
                            "skipped": True,
                            "message": "RFID non détecté",
                        }
                    )
                    continue

                # Cas 3: Filament présent et RFID OK
                tray_weight = float(attrs.get("tray_weight", 1000))
                remaining_weight = (tray_weight * remain) / 100.0
                filament_type_str = attrs.get("type", "PLA")
                color_hex = attrs.get("color", "#FFFFFF")

                # Si le slot a déjà une bobine, la mettre à jour
                if slot.spool_id:
                    slot.spool.current_weight = remaining_weight
                    slot.last_sync_weight = remaining_weight
                    slot.last_sync_at = datetime.utcnow()
                    slot.is_active = True
                    db.session.commit()
                    synced += 1
                    results.append(
                        {
                            "slot_id": slot.id,
                            "slot_number": slot.slot_number,
                            "success": True,
                            "action": "updated",
                            "weight": remaining_weight,
                            "spool_id": slot.spool_id,
                        }
                    )
                else:
                    # Créer une nouvelle bobine
                    brand = Brand.query.filter_by(name="Bambu Lab").first() or Brand(
                        name="Bambu Lab"
                    )
                    if not brand.id:
                        db.session.add(brand)
                        db.session.flush()

                    filament_type = FilamentType.query.filter_by(
                        name=filament_type_str
                    ).first()
                    if not filament_type:
                        filament_type = FilamentType(name=filament_type_str)
                        db.session.add(filament_type)
                        db.session.flush()

                    # Gérer la couleur
                    hex_rgb = color_hex[:7] if len(color_hex) > 7 else color_hex
                    color = Color.query.filter_by(hex_code=hex_rgb).first()
                    if not color:
                        color = Color(name=f"Couleur {hex_rgb}", hex_code=hex_rgb)
                        db.session.add(color)
                        db.session.flush()

                    # Créer la bobine
                    spool = Spool(
                        brand_id=brand.id,
                        filament_type_id=filament_type.id,
                        color_id=color.id,
                        diameter=1.75,
                        initial_weight=tray_weight,
                        current_weight=remaining_weight,
                        purchase_date=datetime.utcnow().date(),
                        low_stock_threshold=100,
                        storage_location=f"AMS - Slot {slot.slot_number}",
                        notes=f"Auto-créée depuis HA: {state}",
                    )
                    db.session.add(spool)
                    db.session.flush()

                    # Assigner au slot
                    slot.spool_id = spool.id
                    slot.is_active = True
                    slot.loaded_at = datetime.utcnow()
                    slot.last_sync_weight = remaining_weight
                    slot.last_sync_at = datetime.utcnow()
                    db.session.commit()

                    created += 1
                    logger.info(
                        f"Slot {slot.id}: Nouvelle bobine créée (ID: {spool.id})"
                    )
                    results.append(
                        {
                            "slot_id": slot.id,
                            "slot_number": slot.slot_number,
                            "success": True,
                            "action": "created",
                            "weight": remaining_weight,
                            "spool_id": spool.id,
                        }
                    )

            except Exception as e:
                logger.error(f"Error syncing slot {slot.id}: {str(e)}")
                failed += 1
                results.append(
                    {
                        "slot_id": slot.id,
                        "slot_number": slot.slot_number,
                        "success": False,
                        "error": str(e),
                    }
                )

        logger.info(
            f"Full AMS sync: {synced} updated, {created} created, {deactivated} deactivated, {skipped} skipped, {failed} failed"
        )

        return {
            "success": True,
            "synced": synced,
            "created": created,
            "deactivated": deactivated,
            "skipped": skipped,
            "failed": failed,
            "total": len(slots),
            "results": results,
        }


# Instance globale du service
homeassistant_service = HomeAssistantService()

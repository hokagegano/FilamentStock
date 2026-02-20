"""
Service pour l'export des données en différents formats
"""

import csv
import json
from io import StringIO
from datetime import datetime
from flask import current_app


class ExportService:
    """Service pour exporter les données"""

    def export_spools_to_csv(self, spools):
        """
        Exporter les bobines en CSV

        Args:
            spools: Liste des bobines à exporter

        Returns:
            StringIO contenant les données CSV
        """
        output = StringIO()
        writer = csv.writer(output)

        # En-têtes
        writer.writerow(
            [
                "ID",
                "Marque",
                "Type",
                "Couleur",
                "Code Hex",
                "Diamètre (mm)",
                "Poids initial (g)",
                "Poids actuel (g)",
                "Pourcentage restant (%)",
                "Seuil stock bas (g)",
                "Prix (€)",
                "Date d'achat",
                "Emplacement",
                "Notes",
                "Date de création",
            ]
        )

        # Données
        for spool in spools:
            percentage = (
                (spool.current_weight / spool.weight_new * 100)
                if spool.weight_new > 0
                else 0
            )

            writer.writerow(
                [
                    spool.id,
                    spool.brand.name,
                    spool.filament_type.name,
                    spool.color.name,
                    spool.color.hex_code,
                    spool.diameter,
                    spool.weight_new,
                    spool.current_weight,
                    f"{percentage:.1f}",
                    spool.low_stock_threshold,
                    spool.price if spool.price else "",
                    spool.purchase_date.strftime("%Y-%m-%d")
                    if spool.purchase_date
                    else "",
                    spool.location if spool.location else "",
                    spool.notes if spool.notes else "",
                    spool.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                ]
            )

        output.seek(0)
        return output

    def export_spools_to_json(self, spools):
        """
        Exporter les bobines en JSON

        Args:
            spools: Liste des bobines à exporter

        Returns:
            Dictionnaire JSON
        """
        data = []

        for spool in spools:
            percentage = (
                (spool.current_weight / spool.weight_new * 100)
                if spool.weight_new > 0
                else 0
            )

            spool_data = {
                "id": spool.id,
                "brand": {
                    "id": spool.brand.id,
                    "name": spool.brand.name,
                    "website": spool.brand.website,
                },
                "filament_type": {
                    "id": spool.filament_type.id,
                    "name": spool.filament_type.name,
                    "description": spool.filament_type.description,
                },
                "color": {
                    "id": spool.color.id,
                    "name": spool.color.name,
                    "hex_code": spool.color.hex_code,
                },
                "diameter": spool.diameter,
                "weight": {
                    "new": spool.weight_new,
                    "current": spool.current_weight,
                    "percentage": round(percentage, 1),
                    "low_stock_threshold": spool.low_stock_threshold,
                },
                "price": spool.price,
                "purchase_date": spool.purchase_date.isoformat()
                if spool.purchase_date
                else None,
                "location": spool.location,
                "notes": spool.notes,
                "created_at": spool.created_at.isoformat(),
                "updated_at": spool.updated_at.isoformat()
                if spool.updated_at
                else None,
            }

            data.append(spool_data)

        return {
            "export_date": datetime.now().isoformat(),
            "total_spools": len(spools),
            "spools": data,
        }

    def export_usage_history_to_csv(self, usage_history):
        """
        Exporter l'historique d'utilisation en CSV

        Args:
            usage_history: Liste des enregistrements d'utilisation

        Returns:
            StringIO contenant les données CSV
        """
        output = StringIO()
        writer = csv.writer(output)

        # En-têtes
        writer.writerow(
            [
                "ID",
                "Bobine ID",
                "Marque",
                "Type",
                "Couleur",
                "Poids utilisé (g)",
                "Nom du projet",
                "Notes",
                "Date d'utilisation",
            ]
        )

        # Données
        for usage in usage_history:
            writer.writerow(
                [
                    usage.id,
                    usage.spool_id,
                    usage.spool.brand.name,
                    usage.spool.filament_type.name,
                    usage.spool.color.name,
                    usage.weight_used,
                    usage.project_name if usage.project_name else "",
                    usage.notes if usage.notes else "",
                    usage.usage_date.strftime("%Y-%m-%d %H:%M:%S"),
                ]
            )

        output.seek(0)
        return output

    def export_catalog_to_json(self, brands, filament_types, colors):
        """
        Exporter le catalogue complet en JSON

        Args:
            brands: Liste des marques
            filament_types: Liste des types de filament
            colors: Liste des couleurs

        Returns:
            Dictionnaire JSON
        """
        return {
            "export_date": datetime.now().isoformat(),
            "brands": [
                {
                    "id": brand.id,
                    "name": brand.name,
                    "website": brand.website,
                    "spools_count": brand.spools.count(),
                }
                for brand in brands
            ],
            "filament_types": [
                {
                    "id": ft.id,
                    "name": ft.name,
                    "description": ft.description,
                    "print_temp_min": ft.print_temp_min,
                    "print_temp_max": ft.print_temp_max,
                    "bed_temp": ft.bed_temp,
                    "spools_count": ft.spools.count(),
                }
                for ft in filament_types
            ],
            "colors": [
                {
                    "id": color.id,
                    "name": color.name,
                    "hex_code": color.hex_code,
                    "spools_count": color.spools.count(),
                }
                for color in colors
            ],
        }


# Instance globale du service
export_service = ExportService()

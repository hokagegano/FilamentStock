"""
Service Ollama pour l'analyse d'images de labels de filaments
Utilise l'API Ollama avec le modèle qwen3-vl:2b
"""

import requests
import base64
import json
from typing import Dict, Optional, Any
from flask import current_app


class OllamaService:
    """Service pour interagir avec l'API Ollama"""

    def __init__(self):
        self.base_url = None
        self.model = None
        self.timeout = None

    def init_app(self, app):
        """Initialiser le service avec la configuration Flask"""
        self.base_url = app.config.get("OLLAMA_BASE_URL", "http://192.168.3.93:11434")
        self.model = app.config.get("OLLAMA_MODEL", "qwen3-vl:2b")
        self.timeout = app.config.get("OLLAMA_TIMEOUT", 45)

    def analyze_label_image(self, image_path: str) -> Dict[str, Any]:
        """
        Analyse une image de label de filament avec Ollama

        Args:
            image_path: Chemin vers l'image à analyser

        Returns:
            Dictionnaire contenant les informations extraites
        """
        try:
            # Lire et encoder l'image en base64
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode("utf-8")

            # Construire le prompt pour l'analyse
            prompt = self._build_analysis_prompt()

            # Appeler l'API Ollama
            response = self._call_ollama_api(prompt, image_data)

            # Parser la réponse
            extracted_data = self._parse_ollama_response(response)

            return {"success": True, "data": extracted_data, "raw_response": response}

        except FileNotFoundError:
            return {
                "success": False,
                "error": "Fichier image non trouvé",
                "error_type": "file_not_found",
            }
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": "Délai d'attente dépassé lors de la connexion à Ollama",
                "error_type": "timeout",
            }
        except requests.exceptions.ConnectionError:
            return {
                "success": False,
                "error": "Impossible de se connecter au serveur Ollama",
                "error_type": "connection_error",
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Erreur lors de l'analyse: {str(e)}",
                "error_type": "unknown",
            }

    def _build_analysis_prompt(self) -> str:
        """Construire le prompt d'analyse pour Ollama"""
        return """You are analyzing a photo of a 3D printer filament spool box/label. Extract all visible information from this product packaging.

Carefully read all text on the box, label, sticker, or packaging and extract the following information in strict JSON format:

{
  "brand": "manufacturer brand name",
  "filament_type": "material type (PLA, PETG, ABS, TPU, etc.)",
  "color": "filament color name",
  "color_hex": "estimated hex color code (e.g., #FF0000 for red)",
  "weight": "weight in grams (number only)",
  "diameter": "filament diameter in mm (1.75 or 2.85)",
  "price": "price if visible",
  "material_details": "additional material specifications"
}

IMPORTANT INSTRUCTIONS:
- This is a 3D printing filament product - look for brand names like eSUN, Polymaker, Prusament, Sunlu, Overture, Hatchbox, etc.
- Look carefully at ALL text on the packaging, including small print, labels, and stickers
- Material type is usually prominently displayed (PLA, PETG, ABS, TPU, NYLON, ASA, PC, PLA+, etc.)
- Weight is typically shown as "1kg", "1000g", "500g", "750g", etc.
- Diameter is usually "1.75mm" or "2.85mm" (sometimes called 3mm)
- Color name is often printed on the label or shown by the actual filament color
- Color hex: Look at the actual filament spool visible in the image and estimate the hex color code. Be precise.
- Respond ONLY with valid JSON, no additional text before or after
- If information is not visible, use null
- For weight, extract only the number in grams (example: 1000 for 1kg)
- For diameter, normalize to either 1.75 or 2.85
- For filament_type, use standard abbreviations (PLA, PETG, ABS, TPU, ASA, NYLON, PC, PLA+)
- For color_hex, provide a standard hex code with # (e.g., #FF0000, #00FF00, #0000FF)"""

    def _call_ollama_api(self, prompt: str, image_data: str) -> str:
        """
        Appeler l'API Ollama avec l'image et le prompt

        Args:
            prompt: Le prompt d'analyse
            image_data: Image encodée en base64

        Returns:
            Réponse brute de l'API
        """
        url = f"{self.base_url}/api/generate"

        payload = {
            "model": self.model,
            "prompt": prompt,
            "images": [image_data],
            "stream": False,
        }

        response = requests.post(url, json=payload, timeout=self.timeout)

        response.raise_for_status()
        result = response.json()

        return result.get("response", "")

    def _parse_ollama_response(self, response: str) -> Dict[str, Any]:
        """
        Parser la réponse JSON d'Ollama

        Args:
            response: Réponse brute d'Ollama

        Returns:
            Dictionnaire avec les données extraites
        """
        try:
            # Nettoyer la réponse pour extraire le JSON
            response = response.strip()

            # Chercher le JSON dans la réponse
            start_idx = response.find("{")
            end_idx = response.rfind("}") + 1

            if start_idx == -1 or end_idx == 0:
                raise ValueError("Aucun JSON trouvé dans la réponse")

            json_str = response[start_idx:end_idx]
            data = json.loads(json_str)

            # Normaliser les données
            color_name = self._normalize_string(data.get("color"))
            color_hex = data.get("color_hex")

            # Si l'IA n'a pas fourni de hex, essayer de le mapper depuis le nom
            if not color_hex and color_name:
                color_hex = self._map_color_name_to_hex(color_name)

            normalized = {
                "brand": self._normalize_string(data.get("brand")),
                "filament_type": self._normalize_filament_type(
                    data.get("filament_type")
                ),
                "color": color_name,
                "color_hex": self._normalize_hex_code(color_hex),
                "weight": self._normalize_weight(data.get("weight")),
                "diameter": self._normalize_diameter(data.get("diameter")),
                "price": self._normalize_price(data.get("price")),
                "material_details": data.get("material_details"),
            }

            return normalized

        except json.JSONDecodeError as e:
            raise ValueError(f"Réponse JSON invalide: {e}")

    def _normalize_string(self, value: Any) -> Optional[str]:
        """Normaliser une chaîne de caractères"""
        if value is None or value == "null":
            return None
        return str(value).strip()

    def _normalize_filament_type(self, value: Any) -> Optional[str]:
        """Normaliser le type de filament"""
        if value is None:
            return None

        value = str(value).upper().strip()

        # Mapping des variations communes
        type_mapping = {
            "PLA+": "PLA+",
            "PLA PLUS": "PLA+",
            "PETG": "PETG",
            "ABS": "ABS",
            "TPU": "TPU",
            "ASA": "ASA",
            "NYLON": "NYLON",
            "PC": "PC",
            "PLA": "PLA",
        }

        for key, normalized in type_mapping.items():
            if key in value:
                return normalized

        return value

    def _normalize_weight(self, value: Any) -> Optional[float]:
        """Normaliser le poids en grammes"""
        if value is None:
            return None

        try:
            # Extraire le nombre
            if isinstance(value, str):
                value = value.replace("g", "").replace("kg", "").strip()

            weight = float(value)

            # Convertir kg en grammes si nécessaire
            if weight < 10:  # Probablement en kg
                weight = weight * 1000

            return weight

        except (ValueError, TypeError):
            return None

    def _normalize_diameter(self, value: Any) -> Optional[float]:
        """Normaliser le diamètre"""
        if value is None:
            return None

        try:
            if isinstance(value, str):
                value = value.replace("mm", "").strip()

            diameter = float(value)

            # Normaliser à 1.75 ou 2.85
            if diameter < 2.0:
                return 1.75
            else:
                return 2.85

        except (ValueError, TypeError):
            return None

    def _normalize_price(self, value: Any) -> Optional[float]:
        """Normaliser le prix"""
        if value is None:
            return None

        try:
            if isinstance(value, str):
                # Retirer les symboles monétaires
                value = value.replace("€", "").replace("$", "").replace("£", "").strip()

            return float(value)

        except (ValueError, TypeError):
            return None

    def _map_color_name_to_hex(self, color_name: str) -> Optional[str]:
        """
        Mapper un nom de couleur vers un code hex

        Args:
            color_name: Nom de la couleur

        Returns:
            Code hex correspondant ou None
        """
        # Dictionnaire de mapping des couleurs communes de filament 3D
        color_map = {
            # Couleurs de base
            "black": "#000000",
            "white": "#FFFFFF",
            "red": "#FF0000",
            "green": "#00FF00",
            "blue": "#0000FF",
            "yellow": "#FFFF00",
            "orange": "#FF8800",
            "purple": "#8800FF",
            "pink": "#FF00FF",
            "cyan": "#00FFFF",
            "magenta": "#FF00FF",
            # Nuances communes
            "gray": "#808080",
            "grey": "#808080",
            "silver": "#C0C0C0",
            "gold": "#FFD700",
            "bronze": "#CD7F32",
            # Couleurs de filament populaires
            "transparent": "#FFFFFF",
            "clear": "#FFFFFF",
            "natural": "#F5F5DC",
            "beige": "#F5F5DC",
            "brown": "#8B4513",
            "maroon": "#800000",
            "navy": "#000080",
            "teal": "#008080",
            "lime": "#00FF00",
            "olive": "#808000",
            # Variations de rouge
            "crimson": "#DC143C",
            "scarlet": "#FF2400",
            # Variations de bleu
            "sky blue": "#87CEEB",
            "light blue": "#ADD8E6",
            "dark blue": "#00008B",
            # Variations de vert
            "light green": "#90EE90",
            "dark green": "#006400",
            "forest green": "#228B22",
            # Couleurs pastel
            "pastel pink": "#FFD1DC",
            "pastel blue": "#AEC6CF",
            "pastel yellow": "#FDFD96",
            "pastel green": "#77DD77",
            # Noir/Blanc nommés autrement
            "noir": "#000000",
            "blanc": "#FFFFFF",
            "rouge": "#FF0000",
            "vert": "#00FF00",
            "bleu": "#0000FF",
            "jaune": "#FFFF00",
            "orange": "#FF8800",
            "violet": "#8800FF",
            "rose": "#FF00FF",
            "gris": "#808080",
        }

        # Normaliser le nom de couleur (minuscules, sans espaces en trop)
        normalized_name = color_name.lower().strip()

        # Chercher une correspondance exacte
        if normalized_name in color_map:
            return color_map[normalized_name]

        # Chercher une correspondance partielle
        for key, hex_code in color_map.items():
            if key in normalized_name or normalized_name in key:
                return hex_code

        return None

    def _normalize_hex_code(self, value: Any) -> Optional[str]:
        """
        Normaliser un code hex

        Args:
            value: Code hex à normaliser

        Returns:
            Code hex normalisé ou None
        """
        if value is None:
            return None

        hex_str = str(value).strip()

        # Ajouter # si manquant
        if not hex_str.startswith("#"):
            hex_str = "#" + hex_str

        # Vérifier le format (# suivi de 3 ou 6 caractères hex)
        if len(hex_str) == 4:  # Format court #RGB
            # Convertir en format long #RRGGBB
            hex_str = "#" + "".join([c * 2 for c in hex_str[1:]])
        elif len(hex_str) != 7:  # Pas le bon format
            return None

        # Vérifier que ce sont bien des caractères hex valides
        try:
            int(hex_str[1:], 16)
            return hex_str.upper()
        except ValueError:
            return None

    def check_connection(self) -> Dict[str, Any]:
        """
        Vérifier la connexion au serveur Ollama

        Returns:
            Statut de la connexion
        """
        try:
            url = f"{self.base_url}/api/tags"
            response = requests.get(url, timeout=5)
            response.raise_for_status()

            models = response.json().get("models", [])
            model_names = [m.get("name") for m in models]

            model_available = self.model in model_names

            return {
                "success": True,
                "connected": True,
                "model_available": model_available,
                "available_models": model_names,
            }

        except requests.exceptions.RequestException as e:
            return {"success": False, "connected": False, "error": str(e)}


# Instance globale du service
ollama_service = OllamaService()

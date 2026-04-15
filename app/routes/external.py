"""External API helper routes."""
from __future__ import annotations

from flask import Blueprint, jsonify, request

from app.services.openfoodfacts import OpenFoodFactsError, lookup_product

external_bp = Blueprint("external", __name__, url_prefix="")


@external_bp.get("/external/lookup")
def lookup_external_product():
    barcode = request.args.get("barcode")
    name = request.args.get("name")
    if not barcode and not name:
        return jsonify({"error": "validation", "message": "Provide barcode or name"}), 400

    try:
        result = lookup_product(barcode=barcode, name=name)
        return jsonify(result)
    except OpenFoodFactsError as exc:
        return jsonify({"error": "external_api", "message": str(exc)}), 404
    except ValueError as exc:
        return jsonify({"error": "validation", "message": str(exc)}), 400
    except Exception as exc:
        return jsonify({"error": "external_api", "message": str(exc)}), 502

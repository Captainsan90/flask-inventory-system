"""Inventory CRUD routes."""
from __future__ import annotations

from flask import Blueprint, current_app, jsonify, request
import requests

from app.services.openfoodfacts import OpenFoodFactsError, lookup_product, normalize_product
from app.store import create_item, delete_item, find_item, list_items, update_item

inventory_bp = Blueprint("inventory", __name__, url_prefix="")


def _validate_number(value, field_name: str, allow_zero: bool = True):
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} must be a number") from exc
    if not allow_zero and number <= 0:
        raise ValueError(f"{field_name} must be greater than zero")
    return int(number) if number.is_integer() else number


@inventory_bp.get("/inventory")
def get_inventory():
    return jsonify({"count": len(list_items(current_app)), "items": list_items(current_app)})


@inventory_bp.get("/inventory/<int:item_id>")
def get_inventory_item(item_id: int):
    item = find_item(current_app, item_id)
    if not item:
        return jsonify({"error": "not found", "message": f"Item {item_id} not found"}), 404
    return jsonify(item)


@inventory_bp.post("/inventory")
def add_inventory_item():
    payload = request.get_json(silent=True) or {}
    if not payload.get("name"):
        return jsonify({"error": "validation", "message": "name is required"}), 400

    try:
        payload["quantity"] = _validate_number(payload.get("quantity", 0), "quantity") or 0
        payload["price"] = _validate_number(payload.get("price", 0.0), "price") or 0.0
        if payload.get("stock_level") is not None:
            payload["stock_level"] = _validate_number(payload.get("stock_level"), "stock_level")
    except ValueError as exc:
        return jsonify({"error": "validation", "message": str(exc)}), 400

    enrich = bool(payload.pop("enrich_from_api", False))
    if enrich and (payload.get("barcode") or payload.get("name")):
        try:
            external = lookup_product(barcode=payload.get("barcode"), name=payload.get("name"))
            if "product" in external:
                payload["external_data"] = external["product"]
                enriched = normalize_product(external["product"], source="openfoodfacts")
            else:
                enriched = normalize_product(external["products"][0], source="openfoodfacts")
            payload = {**enriched, **payload, "external_data": payload.get("external_data", enriched.get("external_data", {}))}
        except (OpenFoodFactsError, ValueError, requests.RequestException):
            # Keep the manual item if OFF is unavailable.
            pass

    item = create_item(current_app, payload)
    return jsonify(item), 201


@inventory_bp.patch("/inventory/<int:item_id>")
def patch_inventory_item(item_id: int):
    payload = request.get_json(silent=True) or {}
    if not payload:
        return jsonify({"error": "validation", "message": "At least one field is required"}), 400

    numeric_fields = ["quantity", "price", "stock_level"]
    try:
        for field in numeric_fields:
            if field in payload and payload[field] is not None:
                payload[field] = _validate_number(payload[field], field)
    except ValueError as exc:
        return jsonify({"error": "validation", "message": str(exc)}), 400

    item = update_item(current_app, item_id, payload)
    if not item:
        return jsonify({"error": "not found", "message": f"Item {item_id} not found"}), 404
    return jsonify(item)


@inventory_bp.delete("/inventory/<int:item_id>")
def remove_inventory_item(item_id: int):
    deleted = delete_item(current_app, item_id)
    if not deleted:
        return jsonify({"error": "not found", "message": f"Item {item_id} not found"}), 404
    return jsonify({"message": f"Item {item_id} deleted"})


@inventory_bp.post("/inventory/import")
def import_from_openfoodfacts():
    payload = request.get_json(silent=True) or {}
    barcode = payload.get("barcode")
    name = payload.get("product_name") or payload.get("name")
    if not barcode and not name:
        return jsonify({"error": "validation", "message": "Provide barcode or product_name"}), 400

    try:
        external = lookup_product(barcode=barcode, name=name)
        product = external.get("product") or (external.get("products") or [None])[0]
        if not product:
            return jsonify({"error": "external_api", "message": "No matching product found"}), 404
        normalized = normalize_product(product)
        if payload.get("quantity") is not None:
            normalized["quantity"] = _validate_number(payload["quantity"], "quantity")
            normalized["stock_level"] = normalized["quantity"]
        if payload.get("price") is not None:
            normalized["price"] = _validate_number(payload["price"], "price")
        normalized["source"] = "openfoodfacts-import"
        item = create_item(current_app, normalized)
        return jsonify(item), 201
    except OpenFoodFactsError as exc:
        return jsonify({"error": "external_api", "message": str(exc)}), 404
    except ValueError as exc:
        return jsonify({"error": "validation", "message": str(exc)}), 400
    except Exception as exc:
        return jsonify({"error": "external_api", "message": str(exc)}), 502

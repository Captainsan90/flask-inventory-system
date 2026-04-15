"""In-memory storage helpers for the inventory API."""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from threading import Lock
from typing import Any, Dict, List, Optional

STORE_LOCK = Lock()
DEFAULT_SEED = [
    {
        "id": 1,
        "name": "Organic Almond Milk",
        "barcode": "3017624010701",
        "brand": "Silk",
        "category": "Beverages",
        "ingredients_text": "Filtered water, almonds, cane sugar, sea salt",
        "quantity": 24,
        "unit": "cartons",
        "price": 3.99,
        "stock_level": 24,
        "source": "seed",
        "external_data": {
            "product_name": "Organic Almond Milk",
            "brands": "Silk",
            "ingredients_text": "Filtered water, almonds, cane sugar, sea salt",
        },
        "created_at": "2026-04-16T00:00:00Z",
        "updated_at": "2026-04-16T00:00:00Z",
    },
    {
        "id": 2,
        "name": "Peanut Butter Crunch",
        "barcode": "0001234567890",
        "brand": "Daily Farm",
        "category": "Pantry",
        "ingredients_text": "Peanuts, sugar, palm oil, salt",
        "quantity": 12,
        "unit": "jars",
        "price": 5.49,
        "stock_level": 12,
        "source": "seed",
        "external_data": {
            "product_name": "Peanut Butter Crunch",
            "brands": "Daily Farm",
            "ingredients_text": "Peanuts, sugar, palm oil, salt",
        },
        "created_at": "2026-04-16T00:00:00Z",
        "updated_at": "2026-04-16T00:00:00Z",
    },
]


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def reset_store(app) -> None:
    """Ensure the app has a store initialized."""
    if "INVENTORY_STORE" not in app.config or app.config["INVENTORY_STORE"] is None:
        app.config["INVENTORY_STORE"] = deepcopy(DEFAULT_SEED)
    if "NEXT_ID" not in app.config or app.config["NEXT_ID"] is None:
        app.config["NEXT_ID"] = len(app.config["INVENTORY_STORE"]) + 1


def get_store(app) -> List[Dict[str, Any]]:
    reset_store(app)
    return app.config["INVENTORY_STORE"]


def get_next_id(app) -> int:
    reset_store(app)
    current = int(app.config.get("NEXT_ID", 1))
    app.config["NEXT_ID"] = current + 1
    return current


def find_item(app, item_id: int) -> Optional[Dict[str, Any]]:
    store = get_store(app)
    return next((item for item in store if item["id"] == item_id), None)


def create_item(app, payload: Dict[str, Any]) -> Dict[str, Any]:
    store = get_store(app)
    item = {
        "id": get_next_id(app),
        "name": payload["name"],
        "barcode": payload.get("barcode"),
        "brand": payload.get("brand"),
        "category": payload.get("category"),
        "ingredients_text": payload.get("ingredients_text"),
        "quantity": payload.get("quantity", 0),
        "unit": payload.get("unit", "pcs"),
        "price": payload.get("price", 0.0),
        "stock_level": payload.get("stock_level", payload.get("quantity", 0)),
        "source": payload.get("source", "manual"),
        "external_data": payload.get("external_data", {}),
        "created_at": _utc_now(),
        "updated_at": _utc_now(),
    }
    with STORE_LOCK:
        store.append(item)
    return item


def update_item(app, item_id: int, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    item = find_item(app, item_id)
    if not item:
        return None

    field_map = {
        "name": "name",
        "barcode": "barcode",
        "brand": "brand",
        "category": "category",
        "ingredients_text": "ingredients_text",
        "quantity": "quantity",
        "price": "price",
        "unit": "unit",
        "source": "source",
        "stock_level": "stock_level",
    }
    for incoming, stored in field_map.items():
        if incoming in payload and payload[incoming] is not None:
            item[stored] = payload[incoming]

    if "external_data" in payload and payload["external_data"] is not None:
        item["external_data"] = payload["external_data"]

    if "quantity" in payload and payload["quantity"] is not None and "stock_level" not in payload:
        item["stock_level"] = payload["quantity"]

    item["updated_at"] = _utc_now()
    return item


def delete_item(app, item_id: int) -> bool:
    store = get_store(app)
    with STORE_LOCK:
        for index, item in enumerate(store):
            if item["id"] == item_id:
                del store[index]
                return True
    return False


def list_items(app) -> List[Dict[str, Any]]:
    return get_store(app)

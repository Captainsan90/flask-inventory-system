"""Open Food Facts client helpers."""
from __future__ import annotations

from typing import Any, Dict, List, Optional
import requests

BASE_URL = "https://world.openfoodfacts.org"
TIMEOUT = 10


HEADERS = {
    "User-Agent": "InventoryManagementSystem/1.0 (student project; contact: student@example.com)"
}

DEFAULT_FIELDS = [
    "code",
    "product_name",
    "brands",
    "ingredients_text",
    "quantity",
    "categories",
    "image_front_url",
    "nutrition_grades",
]


class OpenFoodFactsError(RuntimeError):
    pass


def _safe_get_json(url: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    try:
        response = requests.get(
            url,
            params=params,
            headers=HEADERS,  
            timeout=TIMEOUT
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as e:
        raise OpenFoodFactsError(f"External API request failed: {str(e)}")


def fetch_by_barcode(barcode: str, fields: Optional[List[str]] = None) -> Dict[str, Any]:
    fields = fields or DEFAULT_FIELDS
    url = f"{BASE_URL}/api/v2/product/{barcode}"

    data = _safe_get_json(url, params={"fields": ",".join(fields)})

    if data.get("status") != 1 or "product" not in data:
        raise OpenFoodFactsError(f"Product not found for barcode {barcode}")

    return data


def search_by_name(name: str, page_size: int = 5, fields: Optional[List[str]] = None) -> Dict[str, Any]:
    fields = fields or DEFAULT_FIELDS
    url = f"{BASE_URL}/api/v2/search"

    params = {
        "search_terms": name,
        "page_size": page_size,
        "fields": ",".join(fields),
    }

    data = _safe_get_json(url, params=params)

    products = data.get("products") or []
    if not products:
        raise OpenFoodFactsError(f"No products found for name {name}")

    return data


def lookup_product(*, barcode: Optional[str] = None, name: Optional[str] = None) -> Dict[str, Any]:
    if barcode:
        return fetch_by_barcode(barcode)
    if name:
        return search_by_name(name)
    raise ValueError("Either barcode or name is required")


def normalize_product(product: Dict[str, Any], *, source: str = "openfoodfacts") -> Dict[str, Any]:
    barcode = product.get("code") or product.get("barcode")
    product_name = product.get("product_name") or product.get("name") or "Unknown product"
    quantity = product.get("quantity") or 0
    categories = product.get("categories")
    ingredients_text = product.get("ingredients_text")
    brand = product.get("brands")

    return {
        "name": product_name,
        "barcode": barcode,
        "brand": brand,
        "category": categories,
        "ingredients_text": ingredients_text,
        "quantity": quantity,
        "unit": "pcs",
        "price": 0.0,
        "stock_level": quantity if isinstance(quantity, (int, float)) else 0,
        "source": source,
        "external_data": {
            "code": barcode,
            "product_name": product_name,
            "brands": brand,
            "ingredients_text": ingredients_text,
            "categories": categories,
            "nutrition_grades": product.get("nutrition_grades"),
            "image_front_url": product.get("image_front_url"),
            "quantity": quantity,
        },
    }
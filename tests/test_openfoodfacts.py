from unittest.mock import Mock, patch

import pytest

from app.services.openfoodfacts import OpenFoodFactsError, fetch_by_barcode, lookup_product, normalize_product, search_by_name


@patch("app.services.openfoodfacts.requests.get")
def test_fetch_by_barcode(mock_get):
    mock_response = Mock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = {
        "status": 1,
        "product": {"code": "3017624010701", "product_name": "Nutella", "brands": "Ferrero"},
    }
    mock_get.return_value = mock_response
    data = fetch_by_barcode("3017624010701")
    assert data["product"]["product_name"] == "Nutella"


@patch("app.services.openfoodfacts.requests.get")
def test_search_by_name(mock_get):
    mock_response = Mock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = {
        "count": 1,
        "products": [{"code": "1", "product_name": "Nutella", "brands": "Ferrero"}],
    }
    mock_get.return_value = mock_response
    data = search_by_name("Nutella")
    assert data["products"][0]["product_name"] == "Nutella"


def test_lookup_requires_input():
    with pytest.raises(ValueError):
        lookup_product()


def test_normalize_product():
    normalized = normalize_product(
        {
            "code": "3017624010701",
            "product_name": "Nutella",
            "brands": "Ferrero",
            "ingredients_text": "Hazelnuts",
            "categories": "Spreads",
            "quantity": "350 g",
            "nutrition_grades": "e",
        }
    )
    assert normalized["name"] == "Nutella"
    assert normalized["external_data"]["nutrition_grades"] == "e"

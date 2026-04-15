from unittest.mock import patch

from app.services.openfoodfacts import OpenFoodFactsError


def test_get_inventory(client):
    response = client.get("/inventory")
    assert response.status_code == 200
    data = response.get_json()
    assert "items" in data
    assert data["count"] >= 2


def test_add_inventory_item(client):
    payload = {
        "name": "Dark Chocolate",
        "quantity": 10,
        "price": 2.5,
        "barcode": "1234567890123",
        "brand": "Cocoa Co",
    }
    response = client.post("/inventory", json=payload)
    assert response.status_code == 201
    data = response.get_json()
    assert data["name"] == "Dark Chocolate"
    assert data["id"] is not None


def test_get_single_item(client):
    response = client.get("/inventory/1")
    assert response.status_code == 200
    assert response.get_json()["id"] == 1


def test_patch_item(client):
    response = client.patch("/inventory/1", json={"price": 4.25, "quantity": 20})
    assert response.status_code == 200
    data = response.get_json()
    assert data["price"] == 4.25
    assert data["quantity"] == 20


def test_delete_item(client):
    create = client.post("/inventory", json={"name": "Temp Item", "quantity": 1, "price": 1.0})
    item_id = create.get_json()["id"]
    response = client.delete(f"/inventory/{item_id}")
    assert response.status_code == 200
    assert response.get_json()["message"] == f"Item {item_id} deleted"


def test_import_route_with_mocked_external_api(client):
    off_response = {
        "status": 1,
        "product": {
            "code": "3017624010701",
            "product_name": "Organic Almond Milk",
            "brands": "Silk",
            "ingredients_text": "Water, almonds",
            "categories": "Beverages",
            "nutrition_grades": "b",
        },
    }
    with patch("app.routes.inventory.lookup_product", return_value=off_response):
        response = client.post("/inventory/import", json={"barcode": "3017624010701", "price": 5.0, "quantity": 7})
    assert response.status_code == 201
    data = response.get_json()
    assert data["source"] == "openfoodfacts-import"
    assert data["name"] == "Organic Almond Milk"
    assert data["price"] == 5.0


def test_external_lookup_failure_is_handled(client):
    with patch("app.routes.external.lookup_product", side_effect=OpenFoodFactsError("Product not found")):
        response = client.get("/external/lookup?barcode=000")
    assert response.status_code == 404

# Flask Inventory Management System

A Flask-based REST API for inventory management with an external Open Food Facts integration, a CLI client, and a pytest suite.

## Features

- CRUD for inventory items stored in an in-memory array
- External Open Food Facts lookup by barcode or product name
- CLI tool for add, list, get, update, delete, import, and lookup
- Unit tests for API routes, CLI behavior, and API integration helpers

## Project Structure

```text
flask_inventory_management_system/
├── app/
│   ├── __init__.py
│   ├── store.py
│   ├── routes/
│   │   ├── external.py
│   │   └── inventory.py
│   └── services/
│       └── openfoodfacts.py
├── cli.py
├── run.py
├── requirements.txt
└── tests/
    ├── conftest.py
    ├── test_api.py
    ├── test_cli.py
    └── test_openfoodfacts.py
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the API

```bash
python run.py
```

The server runs on `http://127.0.0.1:5000`.

## API Endpoints

### GET /inventory
Returns all inventory items.

### GET /inventory/<id>
Returns one item by ID.

### POST /inventory
Creates a new inventory item.

Example body:

```json
{
  "name": "Dark Chocolate",
  "quantity": 10,
  "price": 2.5,
  "barcode": "1234567890123",
  "brand": "Cocoa Co",
  "enrich_from_api": false
}
```

### PATCH /inventory/<id>
Updates any supported fields.

### DELETE /inventory/<id>
Deletes an item.

### POST /inventory/import
Fetches product details from Open Food Facts and saves them to the inventory array.

Example body:

```json
{
  "barcode": "3017624010701",
  "quantity": 8,
  "price": 5.99
}
```

### GET /external/lookup
Queries Open Food Facts directly.

Examples:

```bash
curl "http://127.0.0.1:5000/external/lookup?barcode=3017624010701"
curl "http://127.0.0.1:5000/external/lookup?name=Nutella"
```

## CLI Usage

```bash
python cli.py list
python cli.py get 1
python cli.py add --name "Dark Chocolate" --quantity 10 --price 2.5
python cli.py update 1 --price 3.0 --quantity 15
python cli.py delete 1
python cli.py import --barcode 3017624010701 --quantity 5 --price 4.99
python cli.py find --name Nutella
```

Set a different API server with:

```bash
export API_BASE_URL=http://127.0.0.1:5000
```

## External API Integration

I have used the Open Food Facts v2 product endpoint for barcode lookups and the v2 search endpoint for name-based search. The official documentation notes the product endpoint at `/api/v2/product/{barcode}` and the `fields` parameter for limiting returned data, and it also notes that full-text search is handled through the search API / search-a-licious rather than the barcode endpoint. For this project, barcode lookups use the documented product route and name lookups use the search route as a best-effort enrichment path. 

## Testing

```bash
pytest -q
```

## Example Postman Tests

- `GET /inventory`
- `POST /inventory`
- `PATCH /inventory/1`
- `DELETE /inventory/1`
- `POST /inventory/import`

## Git Workflow

```bash
git init
git checkout -b feature/inventory-api
git add .
git commit -m "Initial Flask inventory API"
git checkout -b feature/openfoodfacts-integration
git add .
git commit -m "Add Open Food Facts lookup"
git checkout main
git merge feature/openfoodfacts-integration
git branch -d feature/inventory-api
git branch -d feature/openfoodfacts-integration
```

## Notes

- Storage is in-memory only, so data resets when the server restarts.
- The Open Food Facts API can return incomplete or unavailable data, so the app keeps manual inventory creation available even when external lookups failll.

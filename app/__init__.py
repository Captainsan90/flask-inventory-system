"""Application factory for the inventory management system."""
from __future__ import annotations

from flask import Flask, jsonify

from .routes.external import external_bp
from .routes.inventory import inventory_bp


def create_app(testing: bool = False) -> Flask:
    app = Flask(__name__)
    app.config["TESTING"] = testing
    app.config["JSON_SORT_KEYS"] = False
    from .store import DEFAULT_SEED
    from copy import deepcopy

    app.config["INVENTORY_STORE"] = deepcopy(DEFAULT_SEED)
    app.config["NEXT_ID"] = len(app.config["INVENTORY_STORE"]) + 1

    register_error_handlers(app)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(external_bp)

    @app.get("/")
    def home():
        return jsonify(
            {
                "message": "Inventory Management API is running",
                "endpoints": ["/inventory", "/inventory/import", "/external/lookup", "/health"],
            }
        )

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    return app


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"error": "bad request", "message": getattr(error, "description", "Invalid request")}), 400

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "not found", "message": getattr(error, "description", "Resource not found")}), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"error": "internal server error", "message": "An unexpected error occurred"}), 500

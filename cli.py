#!/usr/bin/env python3
"""CLI client for the Flask Inventory Management API."""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any, Dict, Optional

import requests

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:5000")
TIMEOUT = float(os.getenv("API_TIMEOUT", "10"))


def _print_json(data: Any) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def _request(method: str, path: str, *, json_body: Optional[Dict[str, Any]] = None, params: Optional[Dict[str, Any]] = None) -> requests.Response:
    url = f"{API_BASE_URL}{path}"
    try:
        response = requests.request(method, url, json=json_body, params=params, timeout=TIMEOUT)
        return response
    except requests.RequestException as exc:
        print(f"Error: unable to reach API at {url}: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


def cmd_list(_: argparse.Namespace) -> None:
    response = _request("GET", "/inventory")
    _print_json(response.json())


def cmd_get(args: argparse.Namespace) -> None:
    response = _request("GET", f"/inventory/{args.item_id}")
    _print_json(response.json())


def cmd_add(args: argparse.Namespace) -> None:
    payload = _build_inventory_payload(args)
    response = _request("POST", "/inventory", json_body=payload)
    _print_json(response.json())


def cmd_update(args: argparse.Namespace) -> None:
    payload = _build_update_payload(args)
    if not payload:
        print("Error: provide at least one field to update.", file=sys.stderr)
        raise SystemExit(2)
    response = _request("PATCH", f"/inventory/{args.item_id}", json_body=payload)
    _print_json(response.json())


def cmd_delete(args: argparse.Namespace) -> None:
    response = _request("DELETE", f"/inventory/{args.item_id}")
    _print_json(response.json())


def cmd_import(args: argparse.Namespace) -> None:
    payload: Dict[str, Any] = {}
    if args.barcode:
        payload["barcode"] = args.barcode
    if args.name:
        payload["product_name"] = args.name
    if args.quantity is not None:
        payload["quantity"] = args.quantity
    if args.price is not None:
        payload["price"] = args.price
    response = _request("POST", "/inventory/import", json_body=payload)
    _print_json(response.json())


def cmd_find(args: argparse.Namespace) -> None:
    params: Dict[str, Any] = {}
    if args.barcode:
        params["barcode"] = args.barcode
    if args.name:
        params["name"] = args.name
    response = _request("GET", "/external/lookup", params=params)
    _print_json(response.json())


def _build_inventory_payload(args: argparse.Namespace) -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "name": args.name,
        "quantity": args.quantity,
        "price": args.price,
    }
    optional_fields = ["barcode", "brand", "category", "ingredients_text", "notes", "unit", "source"]
    for field in optional_fields:
        value = getattr(args, field)
        if value is not None:
            payload[field] = value
    if args.enrich_from_api:
        payload["enrich_from_api"] = True
    return payload


def _build_update_payload(args: argparse.Namespace) -> Dict[str, Any]:
    payload: Dict[str, Any] = {}
    for field in ["name", "quantity", "price", "barcode", "brand", "category", "ingredients_text", "notes", "unit", "source"]:
        value = getattr(args, field)
        if value is not None:
            payload[field] = value
    return payload


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Inventory Management API CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List all inventory items")
    p_list.set_defaults(func=cmd_list)

    p_get = sub.add_parser("get", help="Get one inventory item")
    p_get.add_argument("item_id", type=int)
    p_get.set_defaults(func=cmd_get)

    p_add = sub.add_parser("add", help="Add a new inventory item")
    p_add.add_argument("--name", required=True)
    p_add.add_argument("--quantity", type=float, required=True)
    p_add.add_argument("--price", type=float, required=True)
    p_add.add_argument("--barcode")
    p_add.add_argument("--brand")
    p_add.add_argument("--category")
    p_add.add_argument("--ingredients-text")
    p_add.add_argument("--notes")
    p_add.add_argument("--unit")
    p_add.add_argument("--source")
    p_add.add_argument("--enrich-from-api", action="store_true")
    p_add.set_defaults(func=cmd_add)

    p_update = sub.add_parser("update", help="Update an inventory item")
    p_update.add_argument("item_id", type=int)
    p_update.add_argument("--name")
    p_update.add_argument("--quantity", type=float)
    p_update.add_argument("--price", type=float)
    p_update.add_argument("--barcode")
    p_update.add_argument("--brand")
    p_update.add_argument("--category")
    p_update.add_argument("--ingredients-text")
    p_update.add_argument("--notes")
    p_update.add_argument("--unit")
    p_update.add_argument("--source")
    p_update.set_defaults(func=cmd_update)

    p_delete = sub.add_parser("delete", help="Delete an inventory item")
    p_delete.add_argument("item_id", type=int)
    p_delete.set_defaults(func=cmd_delete)

    p_import = sub.add_parser("import", help="Import/enrich from Open Food Facts by barcode or name")
    p_import.add_argument("--barcode")
    p_import.add_argument("--name")
    p_import.add_argument("--quantity", type=float)
    p_import.add_argument("--price", type=float)
    p_import.set_defaults(func=cmd_import)

    p_find = sub.add_parser("find", help="Query the external Open Food Facts API")
    p_find.add_argument("--barcode")
    p_find.add_argument("--name")
    p_find.set_defaults(func=cmd_find)

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

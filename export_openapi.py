"""
Export the FastAPI OpenAPI spec to a JSON file.

Usage:
    python3 export_openapi.py
"""
import json
import os
import sys

# Ensure the project root is in sys.path so imports work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.main import app


def export_openapi_spec(output_path: str = "openapi.json"):
    """Export the FastAPI OpenAPI spec to a JSON file."""
    spec = app.openapi()
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=2, ensure_ascii=False)
    print(f"OpenAPI spec exported to {output_path}")


if __name__ == "__main__":
    export_openapi_spec()

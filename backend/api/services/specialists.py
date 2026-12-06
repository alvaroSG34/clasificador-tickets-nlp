"""Herramientas locales de consulta para los seis especialistas."""
from __future__ import annotations

import json
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / 'recursos' / 'especialistas.json'


def specialist_config(area: str) -> dict:
    data = json.loads(CATALOG.read_text(encoding='utf-8'))
    item = data[area]
    if not isinstance(item.get('herramienta'), str) or not isinstance(item.get('contenido'), str):
        raise ValueError('El catálogo del especialista no es válido.')
    return item


def tool_schema(item: dict) -> dict:
    return {'name': item['herramienta'], 'description': 'Consulta información ficticia de demostración para esta área.',
            'input_schema': {'type': 'object', 'properties': {'consulta': {'type': 'string', 'maxLength': 3000}},
                             'required': ['consulta'], 'additionalProperties': False}}


def lookup_content(item: dict) -> str:
    """Devuelve la guía general del área."""
    return item['contenido']

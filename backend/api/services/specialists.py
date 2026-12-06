"""Herramientas locales de consulta para los seis especialistas."""
from __future__ import annotations

import json
import unicodedata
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


def lookup_content(item: dict, message: str) -> str:
    """Selecciona una guía por los términos originales del cliente."""
    def normalized(value: str) -> str:
        return ''.join(c for c in unicodedata.normalize('NFKD', value.casefold())
                       if not unicodedata.combining(c))

    text = normalized(message)
    for variant in item.get('variantes', []):
        if any(normalized(term) in text for term in variant['palabras']):
            return variant['contenido']
    return item['contenido']

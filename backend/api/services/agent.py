"""Agente de atención: decisión del LLM y herramienta de clasificación."""
from __future__ import annotations

import json
import logging
import os
import uuid
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from api.model import classify, current_model
from api.db import connect, now

log = logging.getLogger('uvicorn.error')
SYSTEM = ('Eres un asistente de atención al cliente de una empresa. Atiendes consultas sobre '
          'cuentas, facturas, compras, promociones, envíos y contacto. Si falta información pide '
          'una aclaración concreta solo si no se conoce el problema o la gestión solicitada. '
          'No pidas número de pedido, dispositivo, datos de diagnóstico ni información adicional si el problema ya se entiende. '
          'Si está fuera de ese alcance, indícalo brevemente. Para una '
          'consulta suficientemente clara, usa clasificar_consulta con el problema del cliente, '
          'incluyendo los detalles pertinentes de la conversación. No inventes resultados, no '
          'digas que has creado, enviado o derivado tickets y no solicites contraseñas ni datos sensibles. '
          'Tras recibir el resultado indica el área sugerida y que puede enviar el formulario.')
TOOL = {'name': 'clasificar_consulta', 'description': 'Clasifica la solicitud en un área de atención.',
        'input_schema': {'type': 'object', 'properties': {'texto': {'type': 'string', 'maxLength': 3000}},
                         'required': ['texto'], 'additionalProperties': False}}

SPECIALISTS = {
    'Soporte TI': 'Orienta sobre fallos de acceso, aplicaciones y sistemas.',
    'Finanzas': 'Orienta sobre facturas, cobros y reembolsos.',
    'Ventas': 'Orienta sobre precios, compras y contratación.',
    'Marketing': 'Orienta sobre promociones, descuentos y cupones.',
    'Atención al Cliente': 'Orienta sobre contacto y consultas generales.',
    'Logística': 'Orienta sobre entregas, pedidos y envíos.',
}


def call_llm(messages: list[dict], tools: list[dict] | None = None, system: str = SYSTEM) -> dict:
    key = os.getenv('AGENT_API_KEY', '')
    if not key:
        raise RuntimeError('Falta configurar AGENT_API_KEY.')
    base = os.getenv('AGENT_BASE_URL', '').rstrip('/')
    if not base:
        raise RuntimeError('Falta configurar AGENT_BASE_URL.')
    data = {'model': os.getenv('AGENT_MODEL', 'claude-haiku-4-5-20251001'), 'max_tokens': 350,
            'system': system, 'messages': messages}
    if tools:
        data['tools'] = tools
    request = Request(base + '/v1/messages', data=json.dumps(data, ensure_ascii=False).encode('utf-8'),
                      headers={'Authorization': 'Bearer ' + key, 'anthropic-version': '2023-06-01',
                               'Content-Type': 'application/json'}, method='POST')
    try:
        with urlopen(request, timeout=30) as response:
            return json.load(response)
    except (HTTPError, URLError, TimeoutError, ValueError) as exc:
        raise RuntimeError('El servicio de lenguaje no está disponible.') from exc


def _reply(messages: list[dict], trace: dict) -> str:
    try:
        first = call_llm(messages, [TOOL])
        blocks = first.get('content', [])
        uses = [b for b in blocks if b.get('type') == 'tool_use']
        if len(uses) > 1:
            raise RuntimeError('Se excedió el límite de herramientas.')
        if uses:
            use = uses[0]
            args = use.get('input') or {}
            text = args.get('texto') if isinstance(args, dict) else None
            if use.get('name') != 'clasificar_consulta' or not isinstance(text, str) or not text.strip() or len(text) > 3000:
                raise RuntimeError('La herramienta recibió argumentos inválidos.')
            trace['ruta'] = 'clasificacion'
            try:
                model, sha = current_model()
                result = classify(model, text)
            except Exception:
                trace['error'] = 'clasificador_no_disponible'
                trace['herramientas'].append({'nombre': 'clasificar_consulta', 'resultado': None})
                return 'El clasificador no está disponible ahora. Inténtalo de nuevo más tarde.'
            tool_result = {'area': result['label'], 'requiere_aclaracion': result['requires_clarification'],
                           'motivo': result['reason']}
            trace['herramientas'].append({'nombre': 'clasificar_consulta', 'resultado': tool_result, 'modelo_sha256': sha})
            if result['requires_clarification']:
                trace['ruta'] = 'aclaracion_clasificador'
                return 'Necesito más detalles para clasificar tu consulta. ¿Puedes describir el problema o la gestión que necesitas?'
            area = result['label']
            if area not in SPECIALISTS:
                trace['error'] = 'area_desconocida'
                return 'No pude identificar un área de atención válida. Inténtalo de nuevo más tarde.'
            trace['especialista'] = area
            # El segundo turno recibe el resultado real; no se ofrecen más herramientas.
            final = call_llm(messages + [{'role': 'assistant', 'content': blocks},
                             {'role': 'user', 'content': [{'type': 'tool_result', 'tool_use_id': use['id'],
                                                          'content': json.dumps(tool_result, ensure_ascii=False)}]}],
                             system=SYSTEM + ' Eres el especialista de ' + area + '. ' + SPECIALISTS[area] +
                             ' No inventes soluciones ni prometas resultados. Indica el área sugerida.')
            answer = ' '.join(b.get('text', '') for b in final.get('content', []) if b.get('type') == 'text').strip()
        else:
            trace['ruta'] = 'respuesta_directa'
            answer = ' '.join(b.get('text', '') for b in blocks if b.get('type') == 'text').strip()
        if not answer:
            raise RuntimeError('El servicio devolvió una respuesta vacía.')
        return answer
    except Exception as exc:
        trace['error'] = type(exc).__name__
        return 'El asistente no está disponible ahora. Inténtalo de nuevo más tarde.'


def reply(messages: list[dict]) -> dict:
    trace = {'id': uuid.uuid4().hex, 'ruta': None, 'herramientas': [], 'especialista': None, 'error': None}
    answer = _reply(messages, trace)
    tool = trace['herramientas'][0] if trace['herramientas'] else {}
    try:
        conn = connect()
        try:
            conn.execute('INSERT INTO ejecuciones_agente (id, creado_en, ruta, herramienta, resultado, especialista, modelo_sha256, error) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                         (trace['id'], now(), trace['ruta'], tool.get('nombre'),
                          json.dumps(tool['resultado'], ensure_ascii=False) if tool.get('resultado') else None,
                          trace['especialista'], tool.get('modelo_sha256'), trace['error']))
            conn.commit()
        finally:
            conn.close()
    except Exception:
        log.error('No se pudo guardar la ejecución del agente: %s', trace['id'])
        return {'respuesta': 'No se pudo completar la consulta. Inténtalo de nuevo más tarde.', 'id': trace['id']}
    log.info('ejecucion_agente %s', json.dumps(trace, ensure_ascii=False))
    return {'respuesta': answer, 'id': trace['id']}

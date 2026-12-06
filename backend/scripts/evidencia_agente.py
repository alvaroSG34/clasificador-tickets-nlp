"""Ejecuta cinco casos sintéticos del agente con una base SQLite temporal."""
from __future__ import annotations

import argparse
import json
import tempfile
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from api.config import settings
from api.db import connect, init_db
from api.services.agent import reply

CASES = [
    ('acceso', 'No puedo iniciar sesión en mi cuenta: la página muestra error 500.'),
    ('factura', 'No me llegó la factura de octubre y me cobraron dos veces.'),
    ('incompleta', 'Necesito ayuda'),
    ('fuera_de_alcance', 'Dime quién ganó el mundial de fútbol.'),
    ('fallo_clasificador', 'No puedo iniciar sesión en mi cuenta: la página muestra error 500.'),
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='Ruta nueva para guardar el JSON de resultados')
    args = parser.parse_args()
    if args.output.exists():
        parser.error('La ruta de salida ya existe; elige otra para conservar la evidencia anterior.')
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        settings.db_path = Path(tmp) / 'evidencia.db'
        init_db()
        for name, message in CASES:
            if name == 'fallo_clasificador':
                with patch('api.services.agent.current_model', side_effect=RuntimeError('fallo controlado')):
                    response = reply([{'role': 'user', 'content': message}])
            else:
                response = reply([{'role': 'user', 'content': message}])
            with closing(connect()) as conn:
                trace = dict(conn.execute('SELECT * FROM ejecuciones_agente WHERE id=?', (response['id'],)).fetchone())
                specialist_row = conn.execute('SELECT especialista, herramienta, resultado, error '
                                              'FROM ejecuciones_especialista WHERE ejecucion_id=?',
                                              (response['id'],)).fetchone()
                specialist = dict(specialist_row) if specialist_row else None
                ticket = None
                if response.get('codigo_ticket'):
                    row = conn.execute('SELECT codigo, etiqueta_predicha, estado, requiere_revision, orientacion '
                                       'FROM tickets WHERE codigo=?', (response['codigo_ticket'],)).fetchone()
                    if row:
                        ticket = dict(row)
                        ticket['notificaciones'] = conn.execute(
                            'SELECT COUNT(*) FROM notificaciones n JOIN tickets t ON t.id=n.ticket_id '
                            'WHERE t.codigo=?', (response['codigo_ticket'],)).fetchone()[0]
            results.append({'caso': name, 'entrada': message, 'respuesta': response, 'registro': trace,
                            'especialista': specialist, 'ticket': ticket})
            print(f'{name}: {trace["ruta"]}, error={trace["error"]}, ticket={response.get("codigo_ticket")}', flush=True)
    with args.output.open('x', encoding='utf-8') as output:
        json.dump(results, output, ensure_ascii=False, indent=2)
        output.write('\n')
    print(f'Resultados: {args.output}')


if __name__ == '__main__':
    main()

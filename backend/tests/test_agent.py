from unittest.mock import patch
import pytest

from api.config import settings
from api.db import init_db, connect
from api.services.agent import reply, SPECIALISTS


@pytest.fixture(autouse=True)
def agent_db(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, 'db_path', tmp_path / 'agent.db')
    init_db()


def test_direct_response():
    with patch('api.services.agent.call_llm', return_value={'content': [{'type': 'text', 'text': '¿Qué necesitas?'}]}):
        assert reply([{'role': 'user', 'content': 'Ayuda'}])['respuesta'] == '¿Qué necesitas?'


def test_tool_uses_classifier_result():
    tool = {'type': 'tool_use', 'id': 't1', 'name': 'clasificar_consulta', 'input': {'texto': 'No puedo entrar'}}
    first = {'content': [tool]}
    second = {'content': [{'type': 'text', 'text': 'Área sugerida: Soporte TI.'}]}
    result = {'label': 'Soporte TI', 'requires_clarification': False, 'reason': None}
    with patch('api.services.agent.call_llm', side_effect=[first, second]) as llm, \
         patch('api.services.agent.current_model', return_value=(object(), 'sha')), \
         patch('api.services.agent.classify', return_value=result) as classifier:
        assert 'Soporte TI' in reply([{'role': 'user', 'content': 'No puedo entrar'}])['respuesta']
        classifier.assert_called_once()
        assert 'Soporte TI' in str(llm.call_args.args[0])


def test_classifier_failure_is_clear():
    tool = {'type': 'tool_use', 'id': 't1', 'name': 'clasificar_consulta', 'input': {'texto': 'problema'}}
    with patch('api.services.agent.call_llm', return_value={'content': [tool]}), \
         patch('api.services.agent.current_model', side_effect=RuntimeError('sin modelo')):
        assert 'clasificador no está disponible' in reply([{'role': 'user', 'content': 'problema'}])['respuesta']


def test_limit_tools():
    tool = {'type': 'tool_use', 'id': 't1', 'name': 'clasificar_consulta', 'input': {'texto': 'problema'}}
    with patch('api.services.agent.call_llm', return_value={'content': [tool, tool]}), \
         patch('api.services.agent.classify') as classifier:
        assert 'no está disponible' in reply([{'role': 'user', 'content': 'problema'}])['respuesta']
        classifier.assert_not_called()


@pytest.mark.parametrize('area', list(SPECIALISTS))
def test_routes_to_specialist(area):
    tool = {'type': 'tool_use', 'id': 't1', 'name': 'clasificar_consulta', 'input': {'texto': 'consulta sintética'}}
    result = {'label': area, 'requires_clarification': False, 'reason': None}
    with patch('api.services.agent.call_llm', side_effect=[{'content': [tool]}, {'content': [{'type': 'text', 'text': 'Orientación'}]}]) as llm, \
         patch('api.services.agent.current_model', return_value=(object(), 'sha')), \
         patch('api.services.agent.classify', return_value=result):
        response = reply([{'role': 'user', 'content': 'consulta sintética'}])
        assert area in llm.call_args.kwargs['system']
        with connect() as conn:
            row = conn.execute('SELECT * FROM ejecuciones_agente WHERE id=?', (response['id'],)).fetchone()
            assert row['especialista'] == area and row['herramienta'] == 'clasificar_consulta'
            assert 'consulta sintética' not in str(dict(row))


def test_storage_failure():
    with patch('api.services.agent.call_llm', return_value={'content': [{'type': 'text', 'text': 'Hola'}]}), \
         patch('api.services.agent.connect', side_effect=OSError('disco')):
        assert 'No se pudo completar' in reply([{'role': 'user', 'content': 'Hola'}])['respuesta']


@pytest.mark.parametrize(('result', 'expected'), [
    ({'label': None, 'requires_clarification': True, 'reason': 'faltan datos'}, 'más detalles'),
    ({'label': 'Otra área', 'requires_clarification': False, 'reason': None}, 'área de atención válida'),
])
def test_no_specialist_for_clarification_or_unknown(result, expected):
    tool = {'type': 'tool_use', 'id': 't1', 'name': 'clasificar_consulta', 'input': {'texto': 'consulta'}}
    with patch('api.services.agent.call_llm', return_value={'content': [tool]}) as llm, \
         patch('api.services.agent.current_model', return_value=(object(), 'sha')), \
         patch('api.services.agent.classify', return_value=result):
        assert expected in reply([{'role': 'user', 'content': 'consulta'}])['respuesta']
        assert llm.call_count == 1

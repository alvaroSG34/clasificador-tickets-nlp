# Clasificador de tickets — Backend

API FastAPI con tres funciones:

1. Clasificar solicitudes de clientes con el pipeline NLP entrenado en la raíz del proyecto (`..`). La lógica de NLP no se duplica: se carga `pipeline.joblib`.
2. Simular el flujo de soporte: ticket público → clasificación → notificación al área completa → asignación a un empleado.
3. Servir las métricas que justifican la elección del modelo.

El backend, el frontend y el proyecto NLP están integrados en este repositorio.

## Preparación

Usar el entorno `../.venv312` del proyecto NLP (Python 3.12, dependencias y modelo `es_core_news_sm`; ver el README principal). El modelo por defecto es `../artifacts/comparison_customers_v4_lr/`, que contiene el finalista de Regresión Logística y sus informes. Los artefactos son locales y deben obtenerse o generarse por separado. Instalar también las dependencias del backend con `../.venv312/bin/python -m pip install -r requirements.txt` (en Windows: `..\.venv312\Scripts\python.exe -m pip install -r requirements.txt`).

Si se recibió el paquete `modelo_rl` en la raíz del proyecto, copiar su carpeta
`modelo_rl/artifacts/comparison_customers_v4_lr/` a `artifacts/comparison_customers_v4_lr/`.
El SHA-256 esperado de `pipeline.joblib` es
`21ea2065de3173056d067b90e8126b997529f62f95219f10843182ef96f31746`. Los artefactos no se
incluyen en Git, por lo que deben estar disponibles también en el entorno de la defensa.

Desde esta carpeta:

```bash
ADMIN_PASSWORD='elige-una-contraseña' SECRET_KEY='una-clave-larga' \
PYTHONPATH=.. ../.venv312/bin/python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

En PowerShell, desde `backend`:

```powershell
$env:PYTHONPATH = '..'
$env:ADMIN_PASSWORD = 'elige-una-contraseña'
$env:SECRET_KEY = 'una-clave-larga'
..\.venv312\Scripts\python.exe -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

| Variable | Uso |
|---|---|
| `ADMIN_PASSWORD` | Contraseña del panel. Sin ella, `/admin/login` responde 503. |
| `SECRET_KEY` | Firma de tokens. Si falta, se genera una al iniciar y las sesiones se pierden al reiniciar. |
| `MODEL_DIR` | Directorio del modelo, relativo al proyecto NLP. Por defecto `artifacts/comparison_customers_v4_lr`. Para volver a v3: `artifacts/comparison_customers_v3`. |
| `DB_PATH` | Base SQLite. Por defecto `data/tickets.db` (no versionada). Se crea con seis áreas y empleados ficticios. |
| `UMBRAL_REVISION` | Opcional, entre 0 y 1: los tickets con menor confianza van a revisión manual. Es provisional porque las probabilidades no están calibradas. |

La documentación interactiva está en `http://127.0.0.1:8000/docs`.

## Asistente de atención

Configurar `AGENT_API_KEY` y `AGENT_BASE_URL` como variables de entorno antes de iniciar la API.
`AGENT_BASE_URL` contiene la dirección del servicio configurado en el archivo de credenciales.
Opcionalmente, `AGENT_MODEL` selecciona el modelo (por defecto `claude-haiku-4-5-20251001`).
No guardar la clave en el repositorio. En PowerShell: `$env:AGENT_API_KEY = 'tu-clave'`.
El texto de la conversación se envía al proveedor configurado; usar consultas de demostración sin datos sensibles.

La ruta `POST /public/agent` recibe `messages`, una lista alternada de objetos `{role, content}`
que empieza y termina con `user`. El modelo decide responder o solicitar la herramienta
`clasificar_consulta`. El primer turno se limita a una herramienta y una llamada al modelo. Después
de crear el ticket, el especialista dispone como máximo de una herramienta de consulta y dos llamadas
al modelo. El router selecciona uno de seis especialistas mediante el área asignada al ticket. El clasificador recibe los mensajes
originales del usuario, hasta 3.000 caracteres priorizando los más recientes, sin la reformulación del LLM.
La tabla SQLite `ejecuciones_agente`
guarda el identificador, la ruta, la herramienta, su resultado, el especialista, la huella del modelo y
los errores, sin el texto de la consulta. Para consultar una ejecución desde `backend`:

```powershell
..\.venv312\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('data/tickets.db'); print(*c.execute('SELECT * FROM ejecuciones_agente ORDER BY creado_en DESC LIMIT 5'), sep='\n')"
```

Cuando el asistente clasifica una consulta, registra automáticamente un ticket a nombre de «Cliente web».
El servicio de tickets reutiliza la predicción del agente y crea la notificación correspondiente;
si el área está inactiva o no supera el umbral configurado, el ticket va a revisión manual. Las
solicitudes que crean tickets sin pasar por el agente se clasifican de forma independiente.
Los especialistas consultan `api/recursos/especialistas.json`, con políticas de una empresa simulada
para el proyecto educativo. Cada área tiene un contenido general; el modelo puede citar texto literal
de la política y, si no lo hace, el sistema muestra el contenido completo. Los precios y promociones
pertenecen únicamente a esa empresa simulada.
La orientación se limita al texto de esa fuente y se guarda en el ticket. La tabla
`ejecuciones_especialista` registra herramienta, resultado y error; si falla el especialista, se
conserva el ticket sin orientación. No se envían correos.
Para reproducir una demostración,
registrar por separado entradas sintéticas, resultados observados y los identificadores de ejecución.

## Endpoints

| Ruta | Acceso | Descripción |
|---|---|---|
| `GET /health` | público | Estado del modelo y su SHA-256 |
| `POST /public/tickets` | público | `{nombre, email?, mensaje}` → `{codigo, mensaje}`; límite de 10 por minuto e IP |
| `POST /admin/login` | público | `{password}` → token (8 h) |
| `POST /predict` | admin | Clase, probabilidades y trazas NLP |
| `GET /metrics` | admin | Métricas del modelo seleccionado |
| `GET /metrics/models` | admin | Finalistas NB, LR y KNN: CV, matrices de confusión, métricas por clase, costo y sensibilidad |
| `GET /metrics/dataset` | admin | Distribución de clases, tamaños de partición y longitudes (solo agregados) |
| `GET /metrics/test` | admin | Evaluación única en `test`, o `{"estado": "pendiente"}` |
| `GET /admin/dashboard` | admin | Conteos por estado y área, tasa de corrección, últimos tickets |
| `GET/POST/PATCH/DELETE /admin/areas` | admin | Las seis áreas del modelo no se eliminan, solo se desactivan |
| `GET/POST/PATCH/DELETE /admin/empleados` | admin | Con tickets históricos se desactivan en lugar de borrarse |
| `GET /admin/tickets`, `GET/PATCH /admin/tickets/{id}` | admin | Filtros y paginación; asignar empleado, reasignar área, cambiar estado, notas |
| `GET /admin/notificaciones`, `PATCH /admin/notificaciones/{id}`, `POST /admin/notificaciones/marcar-leidas` | admin | Bandeja por área |

**Flujo de un ticket:**

1. El ticket se crea en estado `nuevo` y se clasifica.
2. Si el modelo devuelve un área activa, se guarda **una notificación para el área completa**: «Cliente: … — Mensaje: …».
3. Los saludos, los mensajes sin términos conocidos, las áreas inactivas y los casos en que el modelo no está disponible van a `revision_manual`, sin notificación de área.
4. Estados: `nuevo → asignado → en_progreso → resuelto → cerrado`. Las transiciones no válidas responden 409. Asignar un empleado de otra área responde 422.
5. Si el administrador reasigna el área y la nueva no es la predicha, el ticket queda marcado como corrección del modelo.

Autenticación: un único administrador con token HMAC de la biblioteca estándar. Es una simplificación deliberada para la simulación académica: no hay cuentas por empleado ni canales externos (correo, WhatsApp). `api/services/routing.py` deja un punto de extensión (`notify_external`) para añadirlos.

## Estructura

`api/main.py` (aplicación), `config.py`, `model.py` (carga y clasificación), `db.py` (SQLite y datos semilla), `auth.py`, `schemas.py`, `routers/` (classifier, metrics, public, admin) y `services/routing.py` (enrutamiento y estados).

## Pruebas

```bash
PYTHONPATH=.. ../.venv312/bin/python -m pytest -q
```

En PowerShell: `$env:PYTHONPATH = '..'; ..\.venv312\Scripts\python.exe -m pytest -q`.

Cada prueba usa una base SQLite temporal. Las pruebas de métricas requieren el modelo y sus informes locales. Las respuestas de métricas nunca incluyen textos de mensajes de evaluación.

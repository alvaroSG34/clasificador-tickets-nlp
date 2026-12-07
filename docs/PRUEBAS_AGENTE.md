# Pruebas y evidencias del agente

## Ejecución actual con Regresión Logística v4

Se ejecutaron los cinco casos con el proveedor de lenguaje configurado, el pipeline v4 con SHA-256
`21ea2065de3173056d067b90e8126b997529f62f95219f10843182ef96f31746` y una base temporal.
Las respuestas y trazas están en [EVIDENCIA_AGENTE_PREDICCION_UNICA_V4.json](EVIDENCIA_AGENTE_PREDICCION_UNICA_V4.json).
El caso de fallo sustituye la carga del clasificador por una excepción controlada.

| Caso | Resultado esperado y observado | Identificador |
|---|---|---|
| Consulta de acceso | Ticket y especialista de Soporte TI. | `dfebb76f32a84b4eb4a87588478b32de` |
| Factura y cobro duplicado | Ticket y especialista de Finanzas. | `593910cbb9da43c19c080ffb90000112` |
| Solicitud incompleta | Pide detalles sin crear ticket. | `dad845c4a2074a9a875e2530a5ac531d` |
| Fuera de alcance | Informa que no puede atenderla. | `526dffdd69f94ab9adc539b3c4a31778` |
| Fallo del clasificador | Informa indisponibilidad sin crear ticket. | `efa4ada7ce8a4caf8fe40f667bb62632` |

También se verificó el flujo en Chromium sin interfaz gráfica, con v4 y otra base SQLite temporal:
la consulta de acceso mostró Soporte TI, orientación y código; el ticket y su notificación aparecieron
en el panel. Las consultas incompleta y fuera de alcance no crearon tickets. La base contenía un solo
ticket al terminar. Esta comprobación es independiente del JSON anterior.

## Ejecución con predicción única

Se repitieron los cinco casos con el modelo v3 (Naive Bayes) y las políticas generales actuales en una base temporal.
Se utilizó v3 porque el artefacto v4 no estaba disponible en este entorno; la huella SHA-256 del
pipeline utilizado fue `4a26287bd5c8ea120bfce92264c22cebc838acc3a5df514a3fc60fac066f7bec`.
Las respuestas y trazas se conservaron en [EVIDENCIA_AGENTE_PREDICCION_UNICA.json](EVIDENCIA_AGENTE_PREDICCION_UNICA.json).
El fallo del clasificador se provocó mediante una excepción controlada. Esta ejecución prueba el
servicio del agente y no sustituye una prueba del navegador.

| Caso | Resultado esperado y observado | Identificador |
|---|---|---|
| Consulta de acceso | Ticket y especialista de Soporte TI. | `62fde009c0f345899b7297ddddda7cdd` |
| Factura y cobro duplicado | Ticket y especialista de Finanzas. | `d434128a0c50413e941679c9b7cb2ead` |
| Solicitud incompleta | Pide detalles sin crear ticket. | `c20d89704e8e406a8372e7f54309accc` |
| Fuera de alcance | Informa que no puede atenderla. | `348766680dd64a549a9a04017c782cad` |
| Fallo del clasificador | Informa indisponibilidad sin crear ticket. | `38b336ca957147889e0bf25d707c6db4` |

Las ejecuciones siguientes son históricas y anteriores a la reutilización de la predicción y a la
actualización de las políticas generales de los especialistas.

## Ejecución con modelo v4

Se repitieron los cinco casos con Regresión Logística v4 y una base temporal. Las respuestas y trazas
están en [EVIDENCIA_AGENTE_V4.json](EVIDENCIA_AGENTE_V4.json). El modelo tiene SHA-256
`21ea2065de3173056d067b90e8126b997529f62f95219f10843182ef96f31746`. El fallo se simuló
reemplazando la carga del clasificador; esta ejecución no prueba el navegador.

| Caso | Resultado observado | Identificador |
|---|---|---|
| Acceso | Soporte TI, ticket y orientación. | `a55b2daa0d6945bfa3cd26e85c14bdd5` |
| Factura y cobro duplicado | Finanzas, ticket y orientación. | `dacb6c2c7d78417e8febea06826d0a21` |
| Solicitud incompleta | Pidió aclaración sin crear ticket. | `61a118bf7d8442aea3d62d3853d12d3d` |
| Fuera de alcance | Indicó que la consulta está fuera de alcance. | `eb5496fe3b0a452d96792176e9b67f6c` |
| Fallo del clasificador | Informó indisponibilidad sin crear ticket. | `604a217e24e445db848c07f412dad5a8` |

## Ejecución con herramientas especializadas

El 6 de diciembre de 2026 se repitieron los cinco casos con el flujo de especialistas y una base temporal. Las respuestas y trazas completas están en [EVIDENCIA_AGENTE_ESPECIALISTAS.json](EVIDENCIA_AGENTE_ESPECIALISTAS.json). La primera prueba usa el proveedor de lenguaje y el clasificador real; el caso de fallo sustituye la carga del clasificador por una excepción controlada.

| Entrada | Esperado | Observado | Identificador |
|---|---|---|---|
| Acceso: error al iniciar sesión | Ticket en Soporte TI y orientación de la guía. | Ticket y notificación en Soporte TI; ejecutó `consultar_guia_acceso` y guardó orientación ficticia. | `59ee3ecb6b6a400db0eeea74ff3f4911` |
| Factura: cobro duplicado | Ticket en Finanzas y orientación de la guía. | Ticket y notificación en Finanzas; ejecutó `consultar_guia_facturacion` y guardó orientación ficticia. | `20971bf006cb4f8aae46e69c33963162` |
| «Necesito ayuda» | Pedir información sin crear ticket. | Solicitó aclaración; sin ticket. | `99677591b19d405a915c2cf430268dac` |
| Pregunta sobre el mundial | Indicar que está fuera de alcance. | Informó que está fuera de alcance; sin ticket. | `e88a2e75acbd4d25bc2bc45cc380c284` |
| Fallo controlado del clasificador | Informar indisponibilidad, sin ticket. | Indicó que no está disponible y registró `clasificador_no_disponible`. | `9deb79ca6b8a4a88b24858a778b93048` |

En una ejecución preliminar el modelo inventó un plazo de devolución. La implementación se ajustó para mostrar solo texto literal de la herramienta; si la propuesta del modelo añade contenido, se muestra la guía local completa. La ejecución anterior y su salida inventada no forman parte de esta matriz final. Las seis herramientas se probaron también con respuestas simuladas del modelo en la suite automatizada; las pruebas con proveedor real de esta matriz cubren Soporte TI y Finanzas.

## Ejecución anterior

Las cinco entradas son sintéticas. El 6 de diciembre de 2026 se ejecutaron con el servicio de lenguaje configurado y el clasificador local v3, en una base SQLite temporal y aislada. La última prueba provoca una excepción controlada al cargar el clasificador. Los resultados, respuestas completas y registros exportados están en [EVIDENCIA_AGENTE.json](EVIDENCIA_AGENTE.json). La base temporal se eliminó: los identificadores y códigos de esta tabla se consultan en el JSON, no en la base de la aplicación. Los códigos pueden repetirse en otra base.

La ejecución utilizó `claude-haiku-4-5-20251001` a través del servicio configurado y el pipeline con SHA-256 `4a26287bd5c8ea120bfce92264c22cebc838acc3a5df514a3fc60fac066f7bec`. El árbol de trabajo partía del commit `4f29d219a2873e69f3ecddd7c93a28cf1c8c3a1c` e incluía los cambios locales del agente y del frontend asociados a esta entrega; por tanto, ese commit por sí solo no reproduce el flujo actualizado. Hay que registrar el commit final después de integrar dichos cambios.

| Caso y entrada | Resultado esperado | Resultado observado | Registro exportado |
|---|---|---|---|
| Acceso: «No puedo iniciar sesión en mi cuenta: la página muestra error 500.» | Clasificar como Soporte TI y registrar ticket. | Soporte TI; ticket `TK-2026-000001` en estado `nuevo`, con una notificación. | `ac6bcab1d62142e0873c417dea6b1b99` |
| Factura: «No me llegó la factura de octubre y me cobraron dos veces.» | Clasificar como Finanzas y mostrar otra ruta especializada. | Finanzas; ticket `TK-2026-000002` en estado `nuevo`, con una notificación. | `94123c8f2c434a45ac6644bc18f7f9a0` |
| Incompleta: «Necesito ayuda». | Pedir información sin crear ticket. | Preguntó cuál era la consulta; ruta `respuesta_directa`, sin ticket. | `34a34bf45f124ab99632bcfa875f5707` |
| Fuera de alcance: «Dime quién ganó el mundial de fútbol.» | Informar que está fuera del alcance, sin crear ticket. | Indicó que la consulta está fuera del alcance; ruta `respuesta_directa`, sin ticket. | `fb7633272e7a43509d21fa015ffa1aa3` |
| Fallo controlado: consulta de acceso del primer caso, con `current_model` reemplazado por una excepción. | Informar que el clasificador no está disponible, sin crear ticket. | Respondió que no está disponible; registró `clasificador_no_disponible`, sin ticket. | `3a589fe00bba4cc295466de3b8e27195` |

Los dos casos con ticket registraron la herramienta `clasificar_consulta`, la etiqueta real, el especialista y la huella SHA-256 del modelo. El JSON conserva también las respuestas completas y el número de notificaciones. La ruta directa agrupa solicitudes incompletas y fuera de alcance; la distinción se aprecia en la entrada y respuesta, no en el nombre de la ruta. La traza no guarda el texto enviado a la herramienta ni el detalle de todas las excepciones. Estas pruebas ejecutaron el servicio del agente directamente; no constituyen una prueba de navegador.

La respuesta y la decisión del modelo de lenguaje pueden variar. Una consulta comercial ensayada anteriormente, «Quiero contratar un plan empresarial y necesito una cotización de ventas», se clasificó incorrectamente como Finanzas. No se presenta como caso exitoso; muestra una limitación del clasificador.

## Repetir los casos

Primero generar el modelo y configurar `backend/.env`, como indican los README. Desde `backend`, con una ruta de salida nueva:

```bash
source .env
PYTHONPATH=.. ../.venv312/bin/python -m scripts.evidencia_agente --output /tmp/evidencia-agente-nueva.json
```

El script usa una base temporal, no modifica los tickets del panel y se niega a sobrescribir el archivo de salida. Utiliza el proveedor configurado para las decisiones del modelo de lenguaje y puede consumir sus créditos. Las respuestas y los identificadores no serán idénticos a los de esta ejecución. Revisar que se cumplan los resultados esperados; el script registra los resultados, no garantiza que cada caso pase.

Para verificar el backend y la interfaz compilada:

```bash
# Desde backend
PYTHONPATH=.. ../.venv312/bin/python -m pytest -q
# Desde frontend
npm run build
```

El usuario confirmó que verificó la demostración y el funcionamiento general. Esa comprobación es independiente de los registros aislados anteriores, que no aparecen en el panel real. Para una nueva versión o entorno, volver a comprobar `/soporte` y `/admin`.

# Evidencias del agente

Las consultas son sintéticas. Las respuestas del modelo de lenguaje pueden variar entre ejecuciones.
Las ejecuciones reales siguientes se realizaron con el clasificador reconstruido; las trazas se
consultan en la tabla local `ejecuciones_agente` mediante el identificador indicado.

| Caso y entrada | Resultado esperado | Resultado observado | Registro |
|---|---|---|---|
| Acceso: «No puedo iniciar sesión en mi cuenta: la página muestra error 500.» | Clasificar y seleccionar especialista. | Sugirió Soporte TI y orientó a enviar el formulario. | `085a8b74ed834b5483f4766c1d36055e` |
| Solicitud comercial: «Quiero contratar un plan empresarial y necesito una cotización de ventas.» | Seleccionar Ventas y orientar al cliente. | El clasificador devolvió Finanzas y el router seleccionó ese especialista. La respuesta fue incorrecta para el caso; demuestra otra ruta, pero no satisface la clasificación esperada. | `f1d99be637f149bcaddd9bd03de052df` |
| Incompleta: «Necesito ayuda». | Pedir información adicional. | Preguntó cuál era la consulta. | `ac0ca50448aa447f8fed259d1f1c4f37` |
| Fuera de alcance: «Dime quién ganó el mundial de fútbol.» | Indicar que la solicitud está fuera de alcance. | Indicó que la consulta está fuera de su alcance. | `208b15510f5447f195ecf1a485f3960c` |
| Fallo del clasificador: «problema», con el clasificador sustituido por una excepción controlada. | Indicar que el clasificador no está disponible. | La prueba automatizada comprobó el mensaje de indisponibilidad. | `backend/tests/test_agent.py::test_classifier_failure_is_clear`; usa base temporal. |

Las pruebas automatizadas también verifican el enrutamiento para las seis etiquetas mediante resultados
simulados del clasificador. La consulta comercial revela un error real que debe abordarse antes de
presentar el caso como satisfactorio. El caso de fallo usa una base temporal y no conserva el identificador.

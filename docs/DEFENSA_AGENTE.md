# Guion para la defensa individual

El límite de dos minutos incluye las preguntas del docente. Este guion asigna hasta 80 segundos a la exposición y la demostración, y reserva 40 segundos para preguntas. Son tiempos objetivo: ensayarlos con cronómetro y ajustar según la velocidad del servicio.

1. **Caso de uso (10 s).** «El agente atiende consultas de clientes. Usa el clasificador del primer parcial para asignar un área, registrar un ticket y dar un código de seguimiento.»
2. **Demostración (35 s).** En `/soporte`, enviar «No puedo iniciar sesión en mi cuenta: la página muestra error 500». Mostrar el área, la orientación ficticia y el código; abrir `/admin` y localizar el ticket y la notificación. El usuario se registra como «Cliente web».
3. **Patrones (20 s).** «En Tool use, el modelo de lenguaje solicita `clasificar_consulta` y el especialista consulta su herramienta. En Router y especialistas, el área asignada selecciona al especialista; el ticket va al área o a revisión manual.»
4. **Límites y pruebas (15 s).** «Se validan entradas y se limitan herramientas. Probamos clasificación, consultas incompletas y fuera de alcance, y fallo del clasificador. Un administrador puede corregir el área.» Mostrar la [matriz de pruebas](PRUEBAS_AGENTE.md) si hay tiempo.

Posibles preguntas:

- **¿El agente inventa la clasificación?** No: el backend ejecuta el pipeline NLP entrenado y usa su resultado para seleccionar el área. El texto clasificado procede de los mensajes originales del usuario.
- **¿Cuándo se crea el ticket?** Después de obtener una clasificación válida, que se reutiliza al registrarlo. Si el área está inactiva o no supera el umbral configurado, el ticket pasa a revisión manual.
- **¿Qué ocurre si falla la primera clasificación?** Se informa que el clasificador no está disponible y no se crea el ticket.
- **¿Dónde están las evidencias?** En [PRUEBAS_AGENTE.md](PRUEBAS_AGENTE.md) y [EVIDENCIA_AGENTE_PREDICCION_UNICA_V4.json](EVIDENCIA_AGENTE_PREDICCION_UNICA_V4.json); la ejecución registrada usó una base temporal, separada de la demostración del panel.
- **¿Se usó IA durante el desarrollo?** Sí; el uso de Codex se declara en el [informe técnico](INFORME_TECNICO.md#asistencia-de-ia).

El flujo actualizado se verificó en Chromium con v4 y una base temporal, como indica la matriz de pruebas. Antes de la defensa, cada estudiante debe ensayar personalmente el guion y la demostración con cronómetro; la latencia del proveedor puede variar.

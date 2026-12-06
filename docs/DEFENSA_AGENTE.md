# Guion para la defensa individual

El límite de dos minutos incluye las preguntas del docente. Este guion deja aproximadamente medio minuto para ellas; ensayarlo con cronómetro y ajustar según la velocidad de respuesta del servicio.

1. **Caso de uso (10–15 s).** «El agente atiende consultas de clientes. Si entiende el problema, usa el clasificador del primer parcial para asignar un área, registrar un ticket y dar un código de seguimiento.»
2. **Demostración (30–45 s).** En `/soporte`, escribir «No puedo iniciar sesión en mi cuenta: la página muestra error 500». Mostrar el área, la orientación ficticia y el código; abrir `/admin`, actualizar y localizar el ticket y la notificación. El usuario se registra como «Cliente web».
3. **Patrones (20–25 s).** «En Tool use, el modelo de lenguaje solicita `clasificar_consulta`, y el especialista consulta su propia herramienta. En Router y especialistas, el área asignada selecciona el especialista; el ticket se deriva al área o a revisión manual.»
4. **Límites y pruebas (15–20 s).** «Se validan las entradas y se limitan las llamadas. Se probaron una clasificación por área, una consulta incompleta, una fuera de alcance y un fallo del clasificador. El modelo puede equivocarse, por lo que el administrador puede corregir el área.» Mostrar la [matriz de pruebas](PRUEBAS_AGENTE.md) si hay tiempo.

Posibles preguntas:

- **¿El agente inventa la clasificación?** No: el backend ejecuta el pipeline NLP entrenado y usa su resultado para seleccionar el área. El texto clasificado procede de los mensajes originales del usuario.
- **¿Cuándo se crea el ticket?** Después de obtener una clasificación válida, que se reutiliza al registrarlo. Si el área está inactiva o no supera el umbral configurado, el ticket pasa a revisión manual.
- **¿Qué ocurre si falla la primera clasificación?** Se informa que el clasificador no está disponible y no se crea el ticket.
- **¿Dónde están las evidencias?** En [PRUEBAS_AGENTE.md](PRUEBAS_AGENTE.md) y [EVIDENCIA_AGENTE_ESPECIALISTAS.json](EVIDENCIA_AGENTE_ESPECIALISTAS.json); la ejecución registrada usó una base temporal, separada de la demostración del panel.
- **¿Se usó IA durante el desarrollo?** Sí; el uso de Codex se declara en el [informe técnico](INFORME_TECNICO.md#asistencia-de-ia).

La verificación manual anterior corresponde al flujo previo a las herramientas especializadas. Antes de la defensa, comprobar nuevamente el chat y el panel con el flujo actualizado y ajustar el ensayo al tiempo disponible para las preguntas.

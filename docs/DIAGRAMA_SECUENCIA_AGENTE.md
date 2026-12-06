# Diagrama de secuencia del agente

El bloque azul representa **Tool use**; el verde representa **Router y especialistas**.

```mermaid
sequenceDiagram
    actor Cliente
    participant Web as Interfaz de soporte
    participant Agente as Backend del agente
    participant LLM as Modelo de lenguaje
    participant NLP as Clasificador NLP
    participant Tickets as Servicio de tickets
    participant Guía as Herramienta del área
    participant BD as SQLite

    Cliente->>Web: Escribe una consulta
    Web->>Agente: Envía la conversación
    Agente->>Agente: Valida entrada y límites
    Agente->>LLM: Solicita decisión y ofrece clasificar_consulta
    alt Respuesta directa
        LLM-->>Agente: Aclaración o respuesta fuera de alcance
        Agente->>BD: Registra la ruta
        Agente-->>Web: Respuesta sin ticket
    else Solicita clasificar_consulta
        rect rgb(225, 236, 255)
            Note over LLM,NLP: Tool use: clasificación
            LLM-->>Agente: Solicita clasificar_consulta
            Agente->>NLP: Clasifica mensajes originales
            NLP-->>Agente: Área, aclaración o error
        end
        alt Clasificador falla o requiere detalles
            Agente->>BD: Registra la ruta y el resultado
            Agente-->>Web: Informa fallo o pide aclaración
        else Área conocida
            Agente->>BD: Guarda la traza
            Agente->>Tickets: Registra el ticket
            Tickets->>NLP: Vuelve a clasificar el texto
            NLP-->>Tickets: Etiqueta o error
            alt Área activa
                Tickets->>BD: Guarda ticket y notificación
                Tickets-->>Agente: Código y área asignada
                rect rgb(227, 246, 231)
                    Note over Agente,Guía: Router y especialistas
                    Agente->>Agente: Selecciona especialista y herramienta del área
                    Agente->>LLM: Solicita consulta de la herramienta permitida
                    LLM-->>Agente: Solicita herramienta especializada
                    Agente->>Guía: Consulta catálogo ficticio local
                    Guía-->>Agente: Resultado documentado
                    Agente->>LLM: Entrega el resultado de la herramienta
                    LLM-->>Agente: Propuesta de orientación
                    Agente->>Agente: Limita la orientación al texto de la guía
                end
                Agente->>BD: Guarda orientación y traza especializada
                Agente-->>Web: Código y orientación
            else Revisión manual
                Tickets->>BD: Guarda ticket para revisión manual
                Tickets-->>Agente: Código sin área asignada
                Agente-->>Web: Confirmación y código
            end
        end
    end
    Web-->>Cliente: Muestra la respuesta
```

Los seis especialistas usan el mismo modelo de lenguaje, pero cada uno recibe solo su herramienta de consulta. Su información es ficticia y está en `backend/api/recursos/especialistas.json`. Si el modelo añade información no presente en la guía, se muestra la guía literal. Si falla el especialista, se conserva el ticket y se confirma el código sin orientación. No se envían correos. Errores de validación o almacenamiento pueden interrumpir el flujo y generar una respuesta de error.

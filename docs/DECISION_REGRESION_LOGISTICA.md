# Decisión: Regresión Logística como modelo desplegado

> Documento de defensa. Todas las cifras provienen de `artifacts/comparison_customers_v3/report.json` y `test_report.json` (comparación v3: 120 configuraciones, CV estratificada de 3 particiones, semilla 42). No se reentrenó nada ni se volvió a evaluar `test`.

## 1. La decisión en una frase

El sistema pasa de **Naive Bayes** (lematización, unigramas, `alpha=0,1`) a **Regresión Logística** (stemming, unigramas, `C=30`, `class_weight=balanced`). Es el **mismo finalista** que ya se había entrenado y evaluado en v3: obtuvo la mejor media de CV, supera a NB en todas las evaluaciones secundarias y predice unas 20 veces más rápido.

## 2. Qué cambió en el sistema

| | Antes (v3) | Ahora (v4_lr) |
|---|---|---|
| Modelo desplegado | Naive Bayes, lematización, `alpha=0,1` | Regresión Logística, stemming, `C=30`, `balanced` |
| Artefacto | `artifacts/comparison_customers_v3/` | `artifacts/comparison_customers_v4_lr/` |
| SHA-256 del pipeline | `65de797d…` | `21ea2065…` (idéntica al finalista RL registrado en v3) |
| `MODEL_DIR` por defecto del backend | `comparison_customers_v3` | `comparison_customers_v4_lr` |

- `src/models/promote.py` copia el finalista tras verificar su huella y escribe un `report.json` con RL en `selected` y un bloque `promotion` (origen, modelo anterior, regla original, motivo y `decided_after_test: true`).
- v3 no se modificó: sigue siendo el registro de la comparación original. Para volver a NB basta con `MODEL_DIR=artifacts/comparison_customers_v3`.
- El preprocesamiento (`src/nlp/preprocessing.py`) no cambió; solo cambia la variante de reducción que usa el pipeline (stemming).

## 3. Argumentos a favor de Regresión Logística

### 3.1 Gana en todas las mediciones que tenemos

| Evaluación | Naive Bayes | Regresión Logística | Diferencia |
|---|---:|---:|---:|
| F1 macro, CV (15.560 msg.) | 0,9689 ± 0,0033 | **0,9715** ± 0,0033 | +0,0027 |
| Exactitud fuera de partición (CV) | 96,6 % | **97,0 %** | +0,4 pp |
| Validación SID (194 msg.): F1 macro / errores | 0,9572 / 10 | **0,9735 / 7** | −3 errores |
| Validación adicional (448 msg.): F1 macro / errores | 0,9538 / 25 | **0,9629 / 20** | −5 errores |
| CV agrupado por intención (intenciones no vistas) | 0,4018 | **0,4568** | +0,055 |
| Conjunto simulado (24 msg.): aciertos | 16 | **18** | +2 |
| `test` (707 msg.), evaluación única: F1 macro / errores | 0,9586 / 33 | **0,9597 / 29** | −4 errores |

**Consistencia por partición.** En las 3 particiones del CV, RL supera al NB desplegado (+0,0046, +0,0011, +0,0023). En el CV agrupado también gana en las 3 (0,39 frente a 0,30; 0,52 frente a 0,47; 0,45 frente a 0,43). No es una media inflada por una sola partición favorable.

### 3.2 Generaliza mejor a formulaciones nuevas

El CV agrupado deja fuera **intenciones completas**: el modelo tiene que clasificar tipos de solicitud que nunca vio. Es la prueba más parecida a un cliente real que escribe a su manera. Ahí RL obtiene 0,457 frente a 0,402 de NB: es la mayor diferencia entre los dos modelos (+5,5 puntos) y apunta en la misma dirección que el conjunto simulado (18 frente a 16 de 24).

Hay una explicación técnica. NB supone que los términos son independientes y suma la evidencia de cada uno. RL ajusta los pesos **en conjunto**: si dos términos siempre aparecen juntos, no cuenta dos veces la misma evidencia, y puede dar peso negativo a términos que descartan un área. Con `class_weight=balanced` además compensa el desbalance (Marketing es el 2,5 % de los datos).

### 3.3 Es más eficiente en producción

| | Naive Bayes | Regresión Logística |
|---|---:|---:|
| Predicción de 1.000 mensajes (pipeline completo) | 808 ms | **42 ms** |
| Entrenamiento | 13,6 s | **0,9 s** |
| Tamaño del artefacto | 1,02 MB | **0,53 MB** |
| Vocabulario TF-IDF | 9.092 | 7.981 |

La diferencia se debe sobre todo al preprocesamiento: la configuración de NB usa lematización con spaCy, que es lenta; RL usa stemming Snowball. En el backend cada ticket se clasifica en tiempo real, así que este es un beneficio concreto.

### 3.4 La configuración es estable, no un pico aislado

`C=30` está en el interior de la rejilla (0,1 · 1 · 10 · 30 · 100), no en el borde. Varias configuraciones de RL quedan entre 0,9693 y 0,9715 (`C=10`, `C=100`, bigramas, lematización). El resultado no depende de haber acertado un único hiperparámetro.

## 4. Por qué antes se eligió NB y por qué ahora se cambia

La regla original, fijada antes de ver resultados, decía: «entre las configuraciones que no queden más de una desviación estándar por debajo de la mejor, elegir la más simple», y declaraba a NB más simple que RL. NB (0,9689) quedaba apenas por encima del umbral (0,9683), así que la regla lo eligió **por parsimonia, no por rendimiento**.

El equipo considera que, en este proyecto, la parsimonia no justifica renunciar al modelo que rinde mejor:

1. **«Más simple» no significa más barato aquí.** NB necesita lematización con spaCy y es 20 veces más lento en el pipeline. Su artefacto, además, ocupa el doble que el de RL.
2. **Las dos son igual de interpretables.** Ambos modelos son lineales sobre TF-IDF: los pesos por término y área de RL se leen igual que las log-probabilidades de NB.
3. **Lo que importa es generalizar a clientes reales.** El mejor indicador disponible (CV agrupado) favorece claramente a RL.

## 5. Lo que hay que reconocer (y decir antes de que lo pregunten)

- **La decisión es posterior a `test`.** Cuando se tomó, ya se conocían las cifras de `test` de los tres finalistas. Por eso el F1 en `test` de RL (0,9597) **ya no es una estimación sin sesgo**. Atenúa el problema que RL no se eligió por `test`: allí la diferencia es mínima (+0,0011) y no habría alcanzado para justificar el cambio. Los argumentos de la sección 3 se apoyan en la CV, el CV agrupado y el costo, que eran conocidos antes de `test`. Aun así, lo correcto es decirlo.
- **La diferencia en el CV principal es pequeña.** +0,0027 está dentro de una desviación estándar (0,0033). No afirmamos que RL sea significativamente mejor en el CV principal; afirmamos que es **igual o mejor en todo** y más rápido.
- **Marketing en `test`:** RL acierta 18 de 19 y NB 19 de 19. Es un solo mensaje, pero es la única métrica en que NB queda por delante.
- **Los datos son mayormente sintéticos (SID).** Un F1 de 0,97 no significa 97 % con clientes reales. La caída a 0,46 en el CV agrupado es la advertencia más honesta.
- **Las probabilidades no están calibradas**, ni las de NB ni las de RL. El umbral de revisión manual del backend sigue siendo provisional.
- **La evaluación humana histórica** (18 de 30) corresponde al modelo anterior (`comparison_customers`), no a RL. Para medir RL con personas se necesitan mensajes humanos nuevos y reservados.

## 6. Preguntas probables y respuestas cortas

**¿No es esto elegir con `test`?**
No se eligió por `test`: allí RL y NB casi empatan (0,9597 frente a 0,9586). Se eligió por la CV, el CV agrupado y el costo, que ya se conocían antes de evaluar `test`. Reconocemos que la decisión es posterior a ver `test`, y por eso declaramos que su cifra ya no es una estimación independiente.

**Si la diferencia está dentro de una desviación, ¿por qué cambiar?**
Porque «empatar» en el CV principal y ganar en todo lo demás, incluido costo y generalización, es razón suficiente para preferirlo. La regla de una desviación desempata por simplicidad, y aquí NB no es más simple en la práctica.

**¿Por qué `class_weight=balanced`?**
Marketing es el 2,5 % del entrenamiento. Sin ponderación, el modelo podría ignorarla y seguir teniendo una exactitud alta. `balanced` da a cada área el mismo peso total, que es coherente con elegir por F1 macro.

**¿Por qué stemming y no lematización?**
En RL, stemming dio el mejor resultado (0,9715 frente a 0,9694 con lematización) y es mucho más rápido. La lematización ayudaba más a NB que a RL.

**¿Qué significa `C=30`?**
Es la inversa de la regularización: valores mayores permiten pesos más grandes. 30 quedó en el interior de la rejilla (10 y 100 dan casi lo mismo), así que no es un valor extremo.

**¿Cómo se sabe que el backend usa exactamente ese modelo?**
El backend verifica la huella SHA-256 del pipeline en cada solicitud y la compara con `report.json`. La huella (`21ea2065…`) es la misma que v3 registró para el finalista RL antes de evaluar `test`.

**¿Y si el jurado prefiere NB?**
El cambio es reversible y queda registrado: `MODEL_DIR=artifacts/comparison_customers_v3` restaura NB sin tocar código.

## 7. Reproducir

```bash
python -m src.models.promote --model logistic_regression \
  --source artifacts/comparison_customers_v3 --output-dir artifacts/comparison_customers_v4_lr \
  --reason "..."
python -m pytest tests/test_promote.py -q
```

El script se niega a sobrescribir una versión existente y a promover el modelo que ya estaba seleccionado.

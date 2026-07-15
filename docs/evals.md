# Evals: cómo se testea el componente de IA

Un clasificador —o un LLM— no se testea con `assertEquals`. Puede dar salidas distintas
para la misma entrada, y varias pueden ser válidas. La respuesta es dejar de testear
*strings* y empezar a medir *calidad agregada*. Eso son las evals.

## Las piezas

### 1. Golden dataset (`evals/dataset.jsonl`)

Casos etiquetados: mensaje + categoría esperada. Es el activo más valioso — más que el
código. 15 casos elegidos para cubrir las 4 categorías y los bordes (fraude vs
facturación, técnico vs cuenta).

```json
{"id": "e01", "message": "No reconozco un cobro, me robaron", "expected_category": "fraude"}
```

### 2. Scorers (`evals/scorers.py`)

- **accuracy** — proporción de categorías correctas. La métrica principal.
- **mean_confidence** — cuán "seguro" está el clasificador en promedio.
- **calibration_gap** — `confianza media − accuracy`. Si es muy positivo, el modelo está
  *sobreconfiado* (dice 0.9 de seguridad pero acierta 0.6). Eso solo se ve midiendo, nunca
  mirando respuestas sueltas.

Los scorers tienen sus propios unit tests: **al que mide también hay que probarlo**.

### 3. Runner con guardia de regresión (`evals/run_evals.py`)

Corre el clasificador sobre el dataset, calcula las métricas y las compara contra un
**baseline** versionado (`baseline.json`). Si la accuracy cae más que la tolerancia,
falla con exit 1.

```bash
python -m evals.run_evals                  # evalúa vs baseline
python -m evals.run_evals --update-baseline  # fija el baseline actual
```

## Qué significa "regresión" acá

No existe un número mágico de "está bien". Lo que importa es **no bajar respecto de ayer**.
El baseline captura la calidad conocida; cada cambio (de prompt, de modelo, de reglas) se
compara contra él. Si mejorás una métrica pero rompés otra sin querer, el reporte lo
muestra antes del merge. Es control estadístico de calidad, no una aserción binaria.

## Por qué es agnóstico del proveedor

El runner recibe cualquier objeto que cumpla el `Protocol` `Classifier`. Hoy es el
`StubClassifier` determinista; mañana es un `LLMProvider` que llama a un modelo real. El
harness —dataset, scorers, baseline, gate— no cambia. Justamente por eso el patrón sirve:
lo que aprendés midiendo un stub se traslada intacto a medir un LLM en producción.

# La pirámide de testing, aplicada

Este repo materializa la pirámide en un sistema real (una API con un componente de IA
y una UI). La idea: muchos tests baratos y herméticos en la base; pocos, caros y
valiosos en la cima. Cada nivel responde una pregunta distinta.

## Nivel 1 — Unit (25 tests)

**Pregunta:** ¿la lógica pura es correcta?

Clasificador, transformación de transacciones y scorers de evals — todo como funciones
sin framework, sin red, sin navegador. Corren en milisegundos y son el 80% de la suite.
Un fallo acá señala una regla rota, nada más.

## Nivel 2 — Integración (12 tests)

**Pregunta:** ¿la API arma bien el contrato HTTP?

`FastAPI TestClient` ejerce los endpoints in-process. Acá no importa la lógica (ya se
probó abajo) sino el *wiring*: status codes, forma de la respuesta, validación de Pydantic
(un mensaje vacío da 422, una regla de dominio violada da 422). Es HTTP real sin levantar
un servidor ni pagar latencia de red.

## Nivel 3 — Evals (5 tests)

**Pregunta:** ¿el componente de IA mantiene su calidad?

Este nivel es el que la mayoría de las suites no tiene. El clasificador se evalúa contra
un **golden dataset** etiquetado: accuracy, confianza media y **gap de calibración**. Y se
compara contra un **baseline** para detectar regresión. Está integrado como test (rompe la
suite si la calidad cae) *y* como CLI (`python -m evals.run_evals`) para el pipeline.

Por qué es un nivel aparte: un LLM no responde igual dos veces, así que no se puede
afirmar con `==`. Se mide sobre muchos casos y se controla la tendencia. Ver
[`evals.md`](evals.md).

## Nivel 4 — E2E (3 tests)

**Pregunta:** ¿funciona el sistema entero como lo vive un usuario?

Playwright maneja un **Chromium real** contra un **uvicorn real** (levantado en un thread
por una fixture). Prueba el camino completo: HTML + JS + `fetch` + API + lógica. Usa
auto-waiting (`expect(...).to_have_text`) en vez de `sleep`, así que no introduce flakiness.

Pocos y lentos a propósito: un E2E cuesta segundos y puede fallar por causas ajenas, así
que solo cubren los flujos críticos, no cada caso borde (eso vive abajo).

## La regla que ordena todo

> Cada cosa se prueba en el nivel **más bajo** donde tenga sentido. Si una regla se puede
> verificar con un unit test, no se sube a integración; si algo se puede probar sin
> navegador, no se hace E2E.

Eso mantiene la suite rápida (feedback en < 1s en la base) y confiable (poca superficie
frágil). Un pipeline lento o intermitente es un pipeline que el equipo empieza a ignorar.

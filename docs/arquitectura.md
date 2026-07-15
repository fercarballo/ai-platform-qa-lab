# Arquitectura y decisiones de diseño

## Capas

```text
  HTTP / UI            app.py           FastAPI: valida (Pydantic), delega, traduce errores
     │                    │
     ▼                    ▼
  lógica            services.py         reglas de negocio puras (triage, transform)
     │                    │
     ▼                    ▼
  "modelo"          providers.py        Classifier (Protocol) + StubClassifier
```

Regla: **la lógica no conoce a FastAPI, y FastAPI no tiene lógica.** `app.py` solo orquesta.
Eso permite testear la lógica como funciones puras (unit) sin levantar un servidor.

## Decisión 1 — El clasificador es inyectable (Protocol)

`TriageService` recibe un `Classifier`. La app usa `StubClassifier` por defecto; un test
puede inyectar otro. Beneficio doble:

- La pirámide (unit/integración/E2E) es **hermética y determinista**: sin API keys, sin red.
- Cambiar a un LLM real no toca la app ni los tests de las otras capas — solo se implementa
  el mismo Protocol.

**Alternativa descartada:** llamar a un SDK de LLM directo dentro del servicio. Ata el
código a un proveedor, mete no determinismo en toda la suite y obliga a mockear en cada
test. El Protocol depende de un *contrato*, no de una implementación.

## Decisión 2 — La validación vive en dos lugares, a propósito

- **Forma / tipos** → Pydantic, en la frontera HTTP (un mensaje vacío nunca llega a la
  lógica; da 422 automático).
- **Reglas de negocio** → en `services.py` (moneda soportada, monto positivo), que lanza
  `ValueError` y la API traduce a 422.

Separar "esto no es un request válido" de "esto viola una regla del dominio" hace los
errores más claros y los tests más precisos.

## Decisión 3 — El servidor E2E se levanta en un thread

La fixture `live_server` corre uvicorn en un thread daemon sobre un puerto libre, espera a
que esté aceptando conexiones y lo baja al terminar. Así el E2E prueba un servidor HTTP de
verdad (no el TestClient in-process) sin depender de un proceso externo ni de un puerto fijo
—lo que lo haría frágil en CI—.

## Decisión 4 — `--strict-markers` y evals como gate

- Un marcador con typo es un error, no un test que “pasa” sin correr.
- Las evals no son un script suelto: son un test (`tests/evals_tests`) **y** un paso de CI
  (`python -m evals.run_evals`). La calidad del componente de IA se trata como cualquier
  otra propiedad que el pipeline no deja romper.

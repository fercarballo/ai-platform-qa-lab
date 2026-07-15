# ai-platform-qa-lab

[![CI](https://github.com/fercarballo/ai-platform-qa-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/fercarballo/ai-platform-qa-lab/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%20|%203.12%20|%203.13-blue)
![Coverage](https://img.shields.io/badge/coverage-95%25-brightgreen)
![Tests](https://img.shields.io/badge/tests-45%20green-brightgreen)

Una **mini plataforma de IA y datos** testeada de punta a punta con la **pirámide de
testing completa**: unit, integración, **E2E con Playwright** y **evals** del componente
de IA. Con CI en **GitHub Actions** *y* **Azure Pipelines**.

Es el proyecto que junta todo lo que hago como QA Automation / SDET en un solo lugar
ejecutable y auditable.

> Dominio: **triage de tickets de soporte de Nexo Finanzas** (fintech ficticia). Un endpoint
> clasifica el mensaje de un cliente (categoría, prioridad, resumen, confianza) y otro
> normaliza transacciones. Todo ficticio; sin secretos ni datos reales.

---

## La pirámide, entera y verde

```text
                    ╱╲
                   ╱E2E╲          3 tests · Playwright + Chromium contra uvicorn real
                  ╱──────╲                  (la UI como la vive un usuario)
                 ╱ EVALS  ╲       5 tests · calidad del clasificador vs golden dataset
                ╱──────────╲                (regresión del componente "IA" = gate)
               ╱ INTEGRACIÓN╲     12 tests · API in-process (FastAPI TestClient)
              ╱──────────────╲              (contrato HTTP: status, forma, validación)
             ╱      UNIT       ╲   25 tests · lógica pura: clasificador, transform, scorers
            ╱__________________╲             (herméticos, milisegundos)

            45 tests · 95% cobertura · ruff limpio · CI en 2 plataformas
```

Cada nivel atrapa una clase distinta de problema. Cuanto más arriba, más caro y más
frágil, así que hay menos. La base hermética corre en cada push en < 1 segundo.

---

## La pieza interesante: cómo se testea el componente de IA

El clasificador está detrás de un `Protocol` (`Classifier`). Por defecto usa un
**`StubClassifier` determinista** (por palabras clave), para que unit/integración/E2E
sean **herméticos y sin API keys**. Cambiarlo por un LLM real es implementar el mismo
Protocol — sin tocar la app ni el resto de los tests.

```text
   app.py / tests          Classifier (Protocol)
        │  depende de  ────────────┐
        ▼                          ▼
   TriageService          StubClassifier   ← determinista, para la pirámide
                          (o) LLMProvider   ← implementá el Protocol y listo
```

¿Y dónde entra la naturaleza no determinista de un LLM? En las **evals**. El
`evals/run_evals.py` corre el clasificador sobre un **golden dataset** etiquetado,
calcula accuracy y calibración, y **compara contra un baseline** para detectar regresión.
Es exactamente lo que pondrías a guardar la calidad de un LLM real — y es agnóstico del
proveedor.

```bash
python -m evals.run_evals          # ✅ sin regresión / ❌ exit 1 si la calidad cae
```

---

## Cómo correrlo

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
playwright install chromium          # solo para los E2E

# Base hermética (unit + integración + evals): rápida, sin navegador
pytest -m "not e2e" --cov

# E2E con navegador real
pytest -m e2e

# Todo
pytest

# Levantar la plataforma y jugar con la UI
uvicorn aiplatform.app:app --reload   # http://127.0.0.1:8000
```

---

## Qué cubre de una búsqueda de QA Automation + IA

| Requisito típico | Dónde |
|---|---|
| **pytest** (unit + integración) | `tests/unit`, `tests/integration` |
| **E2E con Playwright** (en Python) | `tests/e2e` (`pytest-playwright`) |
| **API REST** (FastAPI) | `src/aiplatform/app.py` |
| **Evaluación de sistemas de IA / LLM** | `evals/` (golden dataset, scorers, baseline) |
| **Testing de sistemas no deterministas** | evals + calibración |
| **CI/CD** (GitHub **y** Azure) | `.github/workflows/ci.yml`, `azure-pipelines.yml` |
| Cobertura + lint | `pyproject.toml` (pytest-cov, ruff) |

---

## Estructura

```text
src/aiplatform/
  app.py         FastAPI: /health, /api/triage, /api/transform, UI
  providers.py   Classifier (Protocol) + StubClassifier (el "modelo")
  services.py    lógica de negocio (triage, transform) — sin framework
  schemas.py     contratos Pydantic
  static/        UI mínima para E2E
evals/
  dataset.jsonl  golden dataset etiquetado
  scorers.py     accuracy, confianza media, gap de calibración
  run_evals.py   runner + guardia de regresión vs baseline.json
tests/
  unit/          lógica pura (25)
  integration/   API in-process (12)
  e2e/           Playwright + navegador real (3)
  evals_tests/   la calidad de IA como gate (5)
```

## Documentación

- [`docs/piramide-de-testing.md`](docs/piramide-de-testing.md) — qué va en cada nivel y por qué.
- [`docs/evals.md`](docs/evals.md) — cómo se evalúa el componente de IA y qué es "regresión" acá.
- [`docs/arquitectura.md`](docs/arquitectura.md) — la app, la inyección del clasificador, decisiones.

## Repos relacionados

- [`pytest-api-suite`](https://github.com/fercarballo/pytest-api-suite) — testing de API en 3 niveles.
- [`data-quality-testing`](https://github.com/fercarballo/data-quality-testing) — calidad de datos con contratos + SQL.
- [`llm-evals-harness`](https://github.com/fercarballo/llm-evals-harness) — evals de LLM más a fondo.

---

_Autor: Fernando Carballo · QA Automation / SDET — [fercarballo.com](https://fercarballo.com)_

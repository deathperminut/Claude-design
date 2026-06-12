---
name: testing
description: Use when writing, reviewing, or organizing tests for any project. Trigger on "test", "prueba", "unit test", "integration test", "e2e", "playwright", "pytest", "vitest", "testing-library", "coverage", "mock", "fixture", "agrega tests", "escribe tests", or whenever se crea una función nueva en services/, utils/, o models/ — esa capa siempre tiene tests. Applies to Python DS/Flask (pytest), React/Next.js (Vitest + Testing Library), Express (Vitest + Supertest).
---

# Testing — guía pragmática

Testear no es opcional, pero tampoco es un fin en sí mismo. El objetivo es
tener confianza en que el código hace lo que promete — sin que refactorizar
o cambiar algo sea aterrador.

## Filosofía para empezar

Si no has testeado antes, empieza con esto:

> **Un test que verifica el happy path y un caso de error es infinitamente
> mejor que ningún test.**

No persigas el 100% de cobertura. Persigue **confianza en lo importante**.

---

## Los tres niveles — empieza por el 1

### Nivel 1 — Unit tests (empieza aquí)
Testea funciones y servicios en aislamiento. Rápidos, simples, el mayor ROI.
- `services/` → siempre
- `utils/` → siempre
- `models/` → validaciones y métodos
- Componentes UI → solo comportamiento visible, no implementación

### Nivel 2 — Integration tests (cuando tengas ritmo)
Testea que las capas funcionan juntas. Rutas HTTP, flujos entre servicios.
- Endpoints de Flask / Express
- Flujos que cruzan controller → service → model

### Nivel 3 — E2E tests (proyectos maduros, flujos críticos)
Testea la app completa desde el navegador. Solo para los flujos más importantes.
- Login / autenticación
- El flujo principal del producto (checkout, onboarding, etc.)
- No más de 5-10 escenarios por proyecto

---

## Anatomía de un buen test

Todo test tiene exactamente tres partes. Siempre en este orden:

```
Arrange → prepara los datos y el contexto
Act     → ejecuta la función o acción
Assert  → verifica el resultado
```

**Nombres descriptivos — la regla más importante:**
```python
# Mal — no dice nada
def test_user():

# Bien — describe el escenario completo
def test_get_user_returns_none_when_user_does_not_exist():
```

**Un test, una razón para fallar:**
Si un test puede fallar por dos razones distintas, divídelo en dos tests.

---

## Qué testear y qué no

| Testea esto | No testees esto |
|---|---|
| Lógica de negocio en services/ | Getters/setters triviales |
| Transformaciones de datos | Configuración de frameworks |
| Validaciones de input | Código de terceros (pytest, axios, etc.) |
| Manejo de errores | Implementación interna (cómo, no qué) |
| Casos de borde (null, vacío, límite) | |

**Regla de oro:** si refactorizas el código sin cambiar el comportamiento,
los tests no deberían romperse. Si se rompen, estás testeando implementación.

---

## Qué mockear

Mockea todo lo que esté fuera de tu control:
- Base de datos
- APIs externas (requests HTTP)
- Sistema de archivos
- Fecha y hora (`datetime.now()`, `Date.now()`)

No mockees tu propia lógica de negocio — si lo haces, no estás testeando nada.

---

## Python — pytest

### Setup
```toml
# pyproject.toml
[dependency-groups]
dev = [
  "pytest",
  "pytest-cov",
  "pytest-mock",
]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "--cov=app --cov-report=term-missing"
```

### Estructura de carpetas
```
tests/
├── conftest.py              # fixtures compartidos entre tests
├── unit/
│   ├── test_user_service.py
│   └── test_utils.py
└── integration/
    └── test_user_routes.py
```

### Unit test — función pura
```python
# tests/unit/test_normalize.py
import pytest
from utils.preprocessing import normalize_features
import pandas as pd

def test_normalize_returns_zero_mean():
    """Verifica que la normalización produce media cero."""
    # Arrange
    df = pd.DataFrame({"value": [1.0, 2.0, 3.0]})
    # Act
    result = normalize_features(df, columns=["value"])
    # Assert
    assert result["value"].mean() == pytest.approx(0.0, abs=1e-9)


def test_normalize_raises_when_column_missing():
    """Verifica que lanza KeyError si la columna no existe."""
    df = pd.DataFrame({"value": [1.0, 2.0]})
    with pytest.raises(KeyError):
        normalize_features(df, columns=["nonexistent"])


def test_normalize_does_not_mutate_input():
    """Verifica que no modifica el dataframe original."""
    df = pd.DataFrame({"value": [1.0, 2.0, 3.0]})
    original = df["value"].tolist()
    normalize_features(df, columns=["value"])
    assert df["value"].tolist() == original
```

### Unit test — service con mock
```python
# tests/unit/test_user_service.py
def test_get_user_returns_user_when_found(mocker):
    """Verifica que retorna el usuario cuando existe en DB."""
    # Arrange — mockea la DB para no necesitar una real
    mock_db = mocker.patch("app.services.user_service.db")
    mock_db.query.return_value.filter.return_value.first.return_value = {
        "id": "abc", "name": "Juan"
    }
    # Act
    result = get_user_by_id("abc")
    # Assert
    assert result["name"] == "Juan"


def test_get_user_returns_none_when_not_found(mocker):
    """Verifica que retorna None cuando el usuario no existe."""
    mock_db = mocker.patch("app.services.user_service.db")
    mock_db.query.return_value.filter.return_value.first.return_value = None
    result = get_user_by_id("missing-id")
    assert result is None
```

### Integration test — Flask route
```python
# tests/integration/test_user_routes.py
import pytest
from app import create_app

@pytest.fixture()
def client():
    """Cliente de test de Flask — no necesita servidor real."""
    app = create_app({"TESTING": True, "DATABASE_URL": "sqlite:///:memory:"})
    with app.test_client() as client:
        yield client

def test_get_user_returns_404_when_not_found(client):
    response = client.get("/users/nonexistent")
    assert response.status_code == 404

def test_get_user_returns_200_with_data(client, mocker):
    mocker.patch(
        "app.services.user_service.get_user_by_id",
        return_value={"id": "abc", "name": "Juan"}
    )
    response = client.get("/users/abc")
    data = response.get_json()
    assert response.status_code == 200
    assert data["name"] == "Juan"
```

### conftest.py — fixtures compartidos
```python
# tests/conftest.py
import pytest
from app import create_app

@pytest.fixture(scope="session")
def app():
    return create_app({"TESTING": True})

@pytest.fixture()
def sample_user():
    return {"id": "test-id", "name": "Test User", "email": "test@example.com"}
```

### Correr los tests
```bash
uv run pytest                    # todos los tests
uv run pytest tests/unit/        # solo unit tests
uv run pytest -k "test_get_user" # tests que contengan ese nombre
uv run pytest --cov=app          # con reporte de cobertura
```

---

## React / Next.js — Vitest + Testing Library

### Setup
```bash
npm install -D vitest @testing-library/react @testing-library/user-event @testing-library/jest-dom jsdom
```

```ts
// vite.config.ts
import { defineConfig } from 'vite'
export default defineConfig({
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: './src/setupTests.ts',
  },
})
```

```ts
// src/setupTests.ts
import '@testing-library/jest-dom'
```

### Dónde van los tests
```
src/components/Button/
├── Button.tsx
├── Button.module.css
└── Button.test.tsx     ← junto al componente

src/services/
└── userService.test.ts ← junto al servicio

src/hooks/
└── useCounter.test.ts  ← junto al hook
```

### Unit test — componente React
```tsx
// Button.test.tsx
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi } from 'vitest'
import Button from './Button'

describe('Button', () => {
  it('muestra el texto del label', () => {
    render(<Button text="Guardar" onClick={() => {}} />)
    expect(screen.getByRole('button', { name: 'Guardar' })).toBeInTheDocument()
  })

  it('llama onClick cuando se hace click', async () => {
    const handleClick = vi.fn()
    render(<Button text="Guardar" onClick={handleClick} />)
    await userEvent.click(screen.getByRole('button'))
    expect(handleClick).toHaveBeenCalledOnce()
  })

  it('no llama onClick cuando está deshabilitado', async () => {
    const handleClick = vi.fn()
    render(<Button text="Guardar" onClick={handleClick} disabled />)
    await userEvent.click(screen.getByRole('button'))
    expect(handleClick).not.toHaveBeenCalled()
  })
})
```

### Unit test — custom hook
```tsx
// hooks/useCounter.test.ts
import { renderHook, act } from '@testing-library/react'
import { describe, it, expect } from 'vitest'
import { useCounter } from './useCounter'

describe('useCounter', () => {
  it('empieza en el valor inicial', () => {
    const { result } = renderHook(() => useCounter(5))
    expect(result.current.count).toBe(5)
  })

  it('incrementa el contador', () => {
    const { result } = renderHook(() => useCounter(0))
    act(() => result.current.increment())
    expect(result.current.count).toBe(1)
  })
})
```

### Unit test — service
```ts
// services/userService.test.ts
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { getUser } from './userService'
import axiosInstance from './axiosInstance'

vi.mock('./axiosInstance')

describe('userService.getUser', () => {
  beforeEach(() => vi.clearAllMocks())

  it('retorna datos del usuario en caso exitoso', async () => {
    vi.mocked(axiosInstance.get).mockResolvedValue({ data: { id: 'abc', name: 'Juan' } })
    const user = await getUser('abc')
    expect(user.name).toBe('Juan')
  })

  it('lanza error cuando el request falla', async () => {
    vi.mocked(axiosInstance.get).mockRejectedValue(new Error('Network Error'))
    await expect(getUser('abc')).rejects.toThrow('Network Error')
  })
})
```

### Correr los tests
```bash
npm test              # modo watch
npm test -- --run     # una sola vez (CI)
npm test -- --coverage
```

---

## Next.js — E2E con Playwright

Solo cuando el proyecto tenga flujos críticos. No instalar por defecto.

### Setup
```bash
npm install -D @playwright/test
npx playwright install
```

```ts
// playwright.config.ts
import { defineConfig } from '@playwright/test'
export default defineConfig({
  testDir: './e2e',
  use: { baseURL: 'http://localhost:3000' },
  webServer: {
    command: 'npm run dev',
    url: 'http://localhost:3000',
    reuseExistingServer: !process.env.CI,
  },
})
```

### E2E test — login
```ts
// e2e/auth.spec.ts
import { test, expect } from '@playwright/test'

test('redirige al dashboard después de login exitoso', async ({ page }) => {
  await page.goto('/login')
  await page.getByLabel('Email').fill('user@example.com')
  await page.getByLabel('Contraseña').fill('secret123')
  await page.getByRole('button', { name: 'Iniciar sesión' }).click()
  await expect(page).toHaveURL('/dashboard')
})

test('muestra error con credenciales incorrectas', async ({ page }) => {
  await page.goto('/login')
  await page.getByLabel('Email').fill('wrong@example.com')
  await page.getByLabel('Contraseña').fill('wrong')
  await page.getByRole('button', { name: 'Iniciar sesión' }).click()
  await expect(page.getByText('Credenciales incorrectas')).toBeVisible()
})
```

---

## Express — Vitest + Supertest

### Setup
```bash
npm install -D vitest supertest @types/supertest
```

### Integration test — ruta
```ts
// tests/routes/user.routes.test.ts
import { describe, it, expect, vi, beforeEach } from 'vitest'
import request from 'supertest'
import app from '../../src/app'
import * as userService from '../../src/services/user.service'

vi.mock('../../src/services/user.service')

describe('GET /users/:id', () => {
  beforeEach(() => vi.clearAllMocks())

  it('retorna 200 y datos cuando el usuario existe', async () => {
    vi.mocked(userService.getUserById).mockResolvedValue({ id: 'abc', name: 'Juan' })
    const res = await request(app).get('/users/abc')
    expect(res.status).toBe(200)
    expect(res.body.name).toBe('Juan')
  })

  it('retorna 404 cuando el usuario no existe', async () => {
    vi.mocked(userService.getUserById).mockResolvedValue(null)
    const res = await request(app).get('/users/missing')
    expect(res.status).toBe(404)
  })
})
```

---

## Cobertura recomendada para tu caso

| Capa | Objetivo | Por qué |
|---|---|---|
| `services/` y `utils/` | 80%+ | Aquí vive la lógica que importa |
| Rutas / endpoints | Happy path + errores comunes | Valida que la API responde bien |
| Componentes UI | Comportamiento visible | Lo que el usuario ve y puede hacer |
| E2E | Solo flujos críticos (2-5 max) | Caro de mantener, alto valor |

**Regla práctica:** si algo se rompe y te duele, ponle un test.

---

## Flujo recomendado

1. Escribe la función o el componente.
2. Antes de cerrar el archivo, escribe al menos:
   - Un test del happy path
   - Un test del caso de error más probable
3. Corre los tests: `uv run pytest` o `npm test -- --run`
4. Haz commit solo cuando los tests pasen.

---

## Checklist antes de hacer commit

- [ ] Cada función nueva en `services/` o `utils/` tiene al menos un test
- [ ] Los tests cubren el happy path y al menos un caso de error
- [ ] Los nombres de los tests describen el escenario completo
- [ ] No hay `console.log` en los tests
- [ ] `uv run pytest` / `npm test -- --run` pasa sin errores
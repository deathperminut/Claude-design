# SOPHIA — Configuración de Claude Code

Setup completo de Claude Code para proyectos de desarrollo. Incluye skills,
agentes especializados, hooks automáticos, y plugins. Copia la carpeta `.claude/`
a cualquier proyecto nuevo para tener todo listo desde el primer día.

---

## Estructura

```
.claude/
├── CLAUDE.md           — instrucciones globales para Claude + graphify
├── settings.json       — hooks automáticos
├── agents/             — subagentes especializados por rol
│   ├── orchestrator.md
│   ├── code-writer.md
│   ├── reviewer.md
│   ├── test-writer.md
│   ├── documenter.md
│   └── linter.md
├── hooks/
│   └── lint_on_edit.py — formatter automático al editar archivos
└── skills/             — conocimiento especializado por dominio
    ├── deploy/
    ├── documentation/
    ├── frontend-design/
    ├── gitignore/
    ├── repo-structure/
    └── testing/
```

---

## Skills

Los skills son archivos de instrucciones que Claude lee cuando la tarea lo
requiere. No necesitas invocarlos manualmente — Claude los detecta por el
contexto de lo que estás haciendo.

| Skill | Cuándo se activa |
|---|---|
| `documentation` | Al crear o editar funciones y clases |
| `repo-structure` | Al scaffoldear un proyecto nuevo |
| `gitignore` | Al crear un repo o agregar un `.gitignore` |
| `deploy` | Al dockerizar o desplegar a Cloud Run |
| `frontend-design` | Al construir landing pages o UI |
| `testing` | Al escribir tests o crear lógica nueva |

### Stacks soportados

- **Python** — DS/research, Flask API
- **JavaScript/TypeScript** — React, Next.js, Express

---

## Agentes

Sistema multi-agente con modelos optimizados por costo. El orquestador
recibe la tarea, la descompone, y delega a los agentes correctos en paralelo.

```
Tu tarea
    ↓
orchestrator (Opus) — planea y delega
    ↓               ↓               ↓
code-writer      reviewer        test-writer
(Sonnet)         (Haiku)         (Haiku)
    ↓               ↓               ↓
documenter       linter
(Haiku)          (Haiku)
```

| Agente | Modelo | Rol | Skills | Plugins |
|---|---|---|---|---|
| `orchestrator` | Opus | Planea y delega | — | commit-commands, github |
| `code-writer` | Sonnet | Escribe código nuevo | documentation, repo-structure, gitignore | context7, security-guidance |
| `reviewer` | Haiku | Seguridad y correctitud | — | security-guidance |
| `test-writer` | Haiku | Genera tests | testing, documentation | — |
| `documenter` | Haiku | Docstrings y JSDoc | documentation | — |
| `linter` | Haiku | Naming y estructura | documentation | — |

### Cómo usarlos

```bash
# Tarea compleja — el orquestador la descompone
"implementa el endpoint de autenticación con JWT"

# Solo revisión
"revisa el archivo services/user.py"

# Solo tests
"escribe los tests para user_service"

# Solo documentación
"documenta las funciones de utils/preprocessing.py"
```

---

## Hooks

Los hooks se ejecutan automáticamente — no necesitas hacer nada.

| Hook | Cuándo | Qué hace |
|---|---|---|
| `PostToolUse → lint_on_edit.py` | Después de editar cualquier archivo | Formatea con `ruff` (Python) o `prettier + eslint` (JS/TS) |
| `PostToolUse → prompt (Haiku)` | Después de editar cualquier archivo | Revisa seguridad y buenas prácticas — da feedback a Claude si hay issues |
| `Stop → prompt (Haiku)` | Al terminar cada sesión | Genera resumen en `.claude/session-log.md` |

### Requisitos por stack

**Python:**
```bash
uv add --dev ruff
```

**JS/TS:**
```bash
npm install -D prettier eslint
```

### session-log.md

Al final de cada sesión Claude escribe automáticamente un resumen en
`.claude/session-log.md` con los archivos modificados, qué se hizo, y
qué quedó pendiente. Este archivo está en `.gitignore` — es personal.

---

## Plugins

Instalados con project scope — viajan con el repo.

| Plugin | Qué hace | Se activa |
|---|---|---|
| `context7` | Documentación actualizada de librerías | Automático al escribir código |
| `security-guidance` | Advertencias de seguridad en tiempo real | Automático al editar |
| `commit-commands` | Commits convencionales (`feat:`, `fix:`, `chore:`) | `/commit` |
| `github` | Acceso a issues y PRs del repo | `/gh issue 23` |

---

## Graphify

Grafo de conocimiento del codebase. Instalado via `graphify claude install`.

```bash
# Explorar el proyecto
graphify query "cómo funciona la autenticación"
graphify path "UserService" "AuthController"
graphify explain "normalize_features"

# Actualizar el grafo (automático en cada commit via git hook)
graphify update .
```

Claude usa el grafo automáticamente antes de explorar archivos — reduce
tokens y da contexto más preciso que grep o lectura directa.

---

## Uso en un proyecto nuevo

```bash
# 1. Clona o copia la carpeta .claude/
cp -r ~/Projects/SOPHIA/.claude ./nuevo-proyecto/.claude

# 2. Inicializa git
cd nuevo-proyecto
git init

# 3. Instala graphify hooks
graphify hook install
graphify claude install  # actualiza CLAUDE.md con la config de graphify

# 4. Instala dependencias de linting según el stack
# Python:
uv add --dev ruff pytest pytest-cov pytest-mock

# JS/TS:
npm install -D prettier eslint vitest @testing-library/react

# 5. Agrega session-log al .gitignore
echo ".claude/session-log.md" >> .gitignore
```

---

## Decisiones de diseño

**¿Por qué Opus solo para orquestar?**
Opus es el modelo más caro. Usarlo solo para planear y delegar — no para
ejecutar — reduce el costo total de tokens significativamente. Todo el trabajo
de ejecución (escribir, revisar, testear, documentar) corre en Haiku.

**¿Por qué hooks de Haiku en lugar de scripts Python?**
Los hooks `"type": "prompt"` son nativos de Claude Code — sin dependencias,
sin mantenimiento, y Haiku es lo suficientemente capaz para revisión de código
y resúmenes de sesión.

**¿Por qué skills en los agentes?**
Sin `skills:` en el frontmatter, cada subagente empieza con contexto limpio y
no conoce los estándares del proyecto. Con el campo `skills:` Claude Code
inyecta el contenido del skill directamente en el contexto del subagente.

**¿Por qué project scope en los plugins?**
Con project scope los plugins se commitean en `.claude/` y viajan con el repo.
Cualquier proyecto que copie esta configuración tiene los plugins listos sin
configuración adicional.
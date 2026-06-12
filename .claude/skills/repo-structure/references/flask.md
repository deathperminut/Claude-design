# Flask API layout (data science backend)

Python analogue of the Express layered structure. Same roles, Flask idioms.

## Environment
Use uv with the prod/dev split (see python-ds.md): runtime deps in
`[project.dependencies]`, tooling in `[dependency-groups].dev`.
Run in dev with `uv run flask --app wsgi run`.

## Structure
```
app/
├─ __init__.py        # create_app() factory + register global middleware (≈ app.js)
├─ controllers/       # handle request/response (Flask view functions)
│  └─ user_controller.py
├─ routes/            # blueprints: define endpoints, connect to controllers
│  └─ user_routes.py
├─ services/          # business logic + DB/API access
│  └─ user_service.py
├─ models/            # SQLAlchemy models (≈ Mongoose/Sequelize)
│  └─ user.py
├─ middlewares/       # auth, validation, logging, error handling
│  └─ auth.py         #   (decorators, before/after_request, errorhandlers)
└─ utils/             # helpers
   └─ hash_password.py
config/               # config classes per environment + DB
  └─ __init__.py      #   class DevConfig / ProdConfig / TestConfig
tests/                # unit + integration
  └─ services/test_user_service.py
wsgi.py               # app entrypoint (≈ server.js)
.env                  # local config, NEVER committed
.env.example          # documents every variable
pyproject.toml        # uv project
```

## Layering rule (strict)
routes (thin) → controllers (HTTP req/resp) → services (logic + data access) →
models (data). Never put business logic in a route or controller. Never let a
model reach back into HTTP.

## Config
`config/` holds one class per environment; the factory picks one via an env var
(`FLASK_ENV`). Secrets come from `.env`, never hardcoded.

## Documentation (mandatory)
Every function/class gets a NumPy-style docstring: inputs, outputs, description.
Intention-revealing names; pick the right data structure for the job.
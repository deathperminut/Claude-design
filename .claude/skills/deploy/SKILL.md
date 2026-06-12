---
name: deploy
description: Use when deploying any project to Cloud Run, writing a Dockerfile, setting up Cloud Build, or asking where to put environment variables and secrets. Trigger on "deploy", "dockerfile", "cloud run", "cloud build", "contenedor", "containerize", "how do I deploy", "production setup", or whenever a project is ready to ship. Applies to Flask, React, Next.js, and Express. Does NOT apply to Python data science projects.
---

# Deploy — Cloud Run via Cloud Build

Every project (except Python DS) deploys the same way:
1. `Dockerfile` builds the image.
2. `cloudbuild.yaml` defines the CI/CD pipeline — Cloud Build builds and pushes
   the image to Artifact Registry, then deploys to Cloud Run automatically.
3. Environment variables and secrets live in Cloud Run's **Variables & Secrets**
   tab — never in the image, never in the repo.

Local development uses `docker-compose.yml` + `.env` (gitignored).

---

## Stack routing

| Stack | Dockerfile | Notes |
|---|---|---|
| Flask | See: Flask section | Gunicorn, port `$PORT` |
| React | See: React section | Nginx static, multistage |
| Next.js | See: Next.js section | Node server, multistage |
| Express | See: Express section | Node, port `$PORT` |

Read only the section that matches the project stack.

---

## Universal rules

- **Never hardcode the port.** Cloud Run injects `$PORT` (default 8080). Always
  use `CMD` with `$PORT` or read it from the environment.
- **Never put secrets in the image.** No `.env` files copied into the image, no
  `ARG` passing secrets at build time.
- **Image naming convention:**
  ```
  us-east1-docker.pkg.dev/<PROJECT_ID>/cloud-run-source-deploy/<service-name>/<service-name>:$BUILD_ID
  ```
- **Cloud Build trigger:** connect the repo in Cloud Build → create a trigger on
  `main` branch → it runs `cloudbuild.yaml` automatically on every push.

---

## Environment variables and secrets

All variables and secrets are set in Cloud Run's **Variables & Secrets** tab —
not in the image, not in the repo.

**Two types of values in that tab:**

1. **Environment variables** — non-sensitive config (e.g. `FLASK_ENV=production`,
   `NEXT_PUBLIC_API_URL=https://api.example.com`). Set them as plain values.

2. **Secrets** — sensitive values (API keys, DB passwords, tokens). Store them
   in **GCP Secret Manager** first, then reference them in the Variables & Secrets
   tab by clicking "Reference a secret" instead of typing the value directly.
   Cloud Run fetches the secret at runtime; the value never lives in the console
   as plain text.

**How to add a secret to Secret Manager:**
```bash
echo -n "my-secret-value" | gcloud secrets create MY_SECRET_NAME \
  --data-file=- \
  --project=<PROJECT_ID>
```
Then in Cloud Run → Variables & Secrets → add variable → toggle to
"Reference a secret" → select the secret and version.

**Local development:** use `.env` (gitignored) with the same variable names.
`docker-compose.yml` reads from `.env` automatically.

---

## cloudbuild.yaml (universal)

Same file for all stacks — only the service name and image path change.

```yaml
steps:
  - name: 'gcr.io/cloud-builders/docker'
    args:
      - build
      - -t
      - us-east1-docker.pkg.dev/$PROJECT_ID/cloud-run-source-deploy/$SERVICE_NAME/$SERVICE_NAME:$BUILD_ID
      - .

  - name: 'gcr.io/cloud-builders/docker'
    args:
      - push
      - us-east1-docker.pkg.dev/$PROJECT_ID/cloud-run-source-deploy/$SERVICE_NAME/$SERVICE_NAME:$BUILD_ID

  - name: 'gcr.io/google.com/cloudsdktool/cloud-sdk'
    entrypoint: gcloud
    args:
      - run
      - deploy
      - $SERVICE_NAME
      - --image=us-east1-docker.pkg.dev/$PROJECT_ID/cloud-run-source-deploy/$SERVICE_NAME/$SERVICE_NAME:$BUILD_ID
      - --region=us-east1
      - --platform=managed
      - --quiet

images:
  - us-east1-docker.pkg.dev/$PROJECT_ID/cloud-run-source-deploy/$SERVICE_NAME/$SERVICE_NAME:$BUILD_ID

substitutions:
  _SERVICE_NAME: my-service   # override in Cloud Build trigger settings
```

Set `_SERVICE_NAME` in the trigger's substitution variables in the Cloud Build
console — not hardcoded in the file.

---

## Flask

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Install uv
RUN pip install uv --no-cache-dir

# Install dependencies (prod only)
COPY pyproject.toml uv.lock ./
RUN uv sync --no-dev

# Copy source
COPY . .

# Cloud Run injects $PORT — gunicorn reads it
CMD uv run gunicorn --bind 0.0.0.0:$PORT --workers 2 wsgi:app
```

```yaml
# docker-compose.yml (local dev)
services:
  api:
    build: .
    ports:
      - "8080:8080"
    env_file:
      - .env
    environment:
      - PORT=8080
```

---

## React (Vite / CRA — static build)

Multistage: build in Node, serve with Nginx.

```dockerfile
# Stage 1 — build
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2 — serve
FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html

# Nginx config to handle SPA routing + $PORT
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 8080
CMD ["nginx", "-g", "daemon off;"]
```

```nginx
# nginx.conf
server {
    listen 8080;
    root /usr/share/nginx/html;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

```yaml
# docker-compose.yml (local dev)
services:
  web:
    build: .
    ports:
      - "8080:8080"
```

> Note: React env vars baked at build time (`REACT_APP_*` / `VITE_*`) must be
> set as **Cloud Build substitution variables**, not Cloud Run variables — they
> are embedded in the static bundle during `npm run build`, not read at runtime.
> Runtime-only config (feature flags, etc.) must come from an API call.

---

## Next.js

Multistage: build in Node, run with Node (standalone output).

```dockerfile
# Stage 1 — build
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2 — run
FROM node:20-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production

COPY --from=builder /app/public ./public
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static

# Cloud Run injects $PORT
CMD ["node", "server.js"]
```

In `next.config.js`, enable standalone output:
```js
const nextConfig = {
  output: 'standalone',
};
```

```yaml
# docker-compose.yml (local dev)
services:
  web:
    build: .
    ports:
      - "3000:3000"
    env_file:
      - .env.local
    environment:
      - PORT=3000
```

---

## Express

```dockerfile
FROM node:20-alpine
WORKDIR /app

COPY package*.json ./
RUN npm ci --omit=dev

COPY . .

# Cloud Run injects $PORT
CMD ["node", "src/server.js"]
```

```yaml
# docker-compose.yml (local dev)
services:
  api:
    build: .
    ports:
      - "8080:8080"
    env_file:
      - .env
    environment:
      - PORT=8080
```

---

## Checklist before first deploy

- [ ] `Dockerfile` builds locally: `docker build -t test .`
- [ ] Container runs locally: `docker run -p 8080:8080 --env-file .env test`
- [ ] `cloudbuild.yaml` is at the repo root
- [ ] Cloud Build trigger is connected to the repo and pointing to `main`
- [ ] `_SERVICE_NAME` substitution is set in the trigger
- [ ] All secrets are in Secret Manager and referenced in Cloud Run (not plain text)
- [ ] `.env` is in `.gitignore`
- [ ] `.env.example` documents every variable
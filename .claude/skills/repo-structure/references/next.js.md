# Next.js fullstack layout

Combines the React conventions (self-contained components, services layer) with
a backend layer, using the App Router. Frontend + backend live in one repo.

## Structure
```
app/                  # App Router: routes, layouts, pages
│  ├─ (routes)/page.tsx, layout.tsx, loading.tsx
│  └─ api/<resource>/route.ts   # backend: route handlers
components/           # self-contained: Component.tsx + .module.css + .test.tsx
context/              # providers
hooks/                # custom hooks
lib/                  # server-side logic, analogous to backend layers:
│  ├─ services/       #   business logic + DB/API access
│  ├─ models/         #   data models / schema
│  └─ db.ts           #   DB client
services/             # FRONTEND API layer (axios/fetch): client, endpoints, per-domain
utils/                # shared helpers
styles/               # global.css, variables.css
config/               # env + DB configuration
middleware.ts         # auth, redirects, logging (app logic, runs per request)
public/               # static assets
.env.local            # LOCAL only, NEVER committed
.env.example          # documents every variable
```

## Rules
- Server components by default; add `"use client"` only when you need state,
  effects, or browser APIs.
- Backend lives in `app/api/.../route.ts` (route handlers) and `lib/`
  (services → models → db). Keep handlers thin: validate + delegate to a service.
- Two service layers, don't confuse them: `services/` = frontend calling the API;
  `lib/services/` = server-side business logic. Mixing them leaks server code to
  the client.
- Components stay self-contained (TSX + CSS Module + test), same as React.
- Env vars exposed to the browser must be prefixed `NEXT_PUBLIC_`; everything
  else stays server-only.

## Documentation (mandatory)
JSDoc/TSDoc on every exported function, route handler, and service: params,
returns, description. Type everything; intention-revealing names.
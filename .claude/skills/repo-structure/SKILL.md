---
name: repo-structure
description: Use when starting a project, scaffolding folders, or deciding where a file belongs. Routes to standardized per-stack layouts — Python data science research, Flask API, React frontend, Next.js fullstack. Trigger on "set up a project", "scaffold", "how should I structure this", "new repo", "where does this file go".
---

# Repository structure — standardized layouts

When scaffolding or organizing a project, FIRST identify the stack, then read the
matching reference file below and follow it exactly. Do not invent a structure.

| Stack | Read this reference |
|---|---|
| Python data science / research | references/python-ds.md |
| Flask API (DS backend) | references/flask.md |
| React frontend | references/react.md |
| Next.js fullstack | references/nextjs.md |
| Express.js backend | references/express.md |

## Cross-cutting rules (every stack)
- Always create at the root: `.gitignore`, `.env` (NEVER committed), and
  `.env.example` (committed; documents every variable and how it's used).
- Every project gets a `README.md`. Research projects also get a `WORKFLOW.md`
  with a block diagram of the data/ecosystem flow.
- Document as you scaffold: every function and class gets a docstring with
  inputs, outputs, and a description. Use clear, intention-revealing names and
  pick the right data structure for the job. (See the `documentation` skill.)
- After scaffolding, rebuild the Graphify graph so the new layout is mapped.
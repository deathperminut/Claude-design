#!/usr/bin/env python3
"""
Hook: PostToolUse — auto-linter/formatter
Runs automatically after Claude edits any file.

- Python (.py)     → ruff format + ruff check --fix
- JS/TS (.js .jsx .ts .tsx) → prettier + eslint --fix

Requires:
  Python projects: ruff  (`uv add --dev ruff` o `pip install ruff`)
  JS/TS projects:  prettier + eslint en devDependencies del proyecto
"""

import json
import os
import subprocess
import sys

data = json.load(sys.stdin)
path = data.get("tool_input", {}).get("file_path", "")

if not path or not os.path.exists(path):
    sys.exit(0)

ext = os.path.splitext(path)[1]

if ext == ".py":
    subprocess.run(["ruff", "format", path], capture_output=True)
    subprocess.run(["ruff", "check", "--fix", "--silent", path], capture_output=True)

elif ext in (".js", ".jsx", ".ts", ".tsx"):
    subprocess.run(["npx", "prettier", "--write", path], capture_output=True)
    subprocess.run(["npx", "eslint", "--fix", "--quiet", path], capture_output=True)

sys.exit(0)
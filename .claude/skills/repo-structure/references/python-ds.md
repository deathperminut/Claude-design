# Python data science / research layout

## Two required docs at the root
- **README.md** — what the project is, how to set it up, how to run it.
- **WORKFLOW.md** — a block diagram of the ecosystem: data sources → processing
  → experiments → outputs. Use a Mermaid `flowchart` so it renders on GitHub.
  Each block names the stage and the folder/script responsible for it.

## Environment: uv with two dependency sets
Always use a virtual environment, managed by uv. Map prod/dev to uv like this:
- **prod** = runtime deps in `[project.dependencies]`
- **dev** = `[dependency-groups].dev` (jupyter, ipykernel, pytest, ruff, mypy)

```toml
# pyproject.toml
[project]
name = "..."
requires-python = ">=3.11"
dependencies = [          # PROD: needed at runtime
  "pandas", "numpy", "scikit-learn",
]

[dependency-groups]
dev = [                   # DEV: tooling, never shipped to prod
  "jupyter", "ipykernel", "pytest", "ruff", "mypy",
]
```
- Set up dev:   `uv sync`            (installs prod + dev)
- Set up prod:  `uv sync --no-dev`   (installs prod only)
- Add a dep:    `uv add pandas`  /  dev: `uv add --dev pytest`
- Run anything: `uv run python scripts/train.py`

## Root files
- `.gitignore` (see the `gitignore` skill to keep it correct for this stack)
- `.env` — secrets/config, NEVER committed
- `.env.example` — committed; lists every variable with a comment on its use
- `pyproject.toml`, `uv.lock`, `README.md`, `WORKFLOW.md`

## Folder structure (from the root)
- `data/`        — datasets needed for the exercises (gitignore large/raw data)
- `notebooks/`   — `.ipynb` for exercises and experiments (exploration only)
- `scripts/`     — clean, debugged `.py` to run real processes
- `experiments/` — `.py` for tests and throwaway exercises
- `utils/`       — reusable Python: libraries, helpers, shared elements

Rule of the road: code is born in `notebooks/` or `experiments/`. Once it's
proven and reusable, it graduates into `utils/` (importable, tested) or
`scripts/` (a runnable process). Notebooks never import from notebooks.

## Documentation (mandatory)
Every function and class gets a NumPy-style docstring describing inputs,
outputs, and behavior. Example:

```python
def split_dataset(df, test_size=0.2, seed=42):
    """Split a dataframe into train and test sets.

    Parameters
    ----------
    df : pandas.DataFrame
        Full dataset, one row per observation.
    test_size : float, default 0.2
        Fraction held out for testing, in [0, 1).
    seed : int, default 42
        Random seed for reproducibility.

    Returns
    -------
    tuple[pandas.DataFrame, pandas.DataFrame]
        (train_df, test_df).
    """
```
Names reveal intent (`raw_sales`, not `df2`). Choose the right structure:
set for membership, dict for lookup, dataclass for records, generator for
large streams. Don't reach for a list when a set or dict fits.
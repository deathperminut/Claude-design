---
name: documentation
description: Use when writing or editing any function, class, or module, and when reviewing code for readability. Enforces docstrings/JSDoc with inputs, outputs, and a description; intention-revealing names; and choosing the right data structure. Trigger on "document this", "add docstrings", "clean up names", or whenever new functions/classes are created.
---

# Documentation & readability standards

Code is read far more than it is written. Document intent and contracts, not the
obvious. Apply these whenever you create or change a function, class, or module.

## 1. Every function and class gets a docstring
State what it does, its inputs, and its outputs. Document the *contract*, not the
line-by-line mechanics.

### Python — NumPy style
```python
def normalize_features(df, columns, *, clip=None):
    """Scale the given columns to zero mean and unit variance.

    Parameters
    ----------
    df : pandas.DataFrame
        Input data; not mutated.
    columns : list[str]
        Names of numeric columns to normalize.
    clip : float or None, default None
        If set, clip standardized values to [-clip, clip].

    Returns
    -------
    pandas.DataFrame
        A copy of `df` with `columns` normalized.

    Raises
    ------
    KeyError
        If any name in `columns` is missing from `df`.
    """
```

### JavaScript / TypeScript — JSDoc/TSDoc
```js
/**
 * Fetch a user's profile by id.
 * @param {string} userId - Unique user identifier.
 * @param {object} [opts] - Optional settings.
 * @param {boolean} [opts.includeOrders=false] - Embed the user's orders.
 * @returns {Promise<User>} The user profile.
 * @throws {NotFoundError} If no user matches `userId`.
 */
```
In TypeScript, let types carry the shape; the docstring carries the *meaning*
and edge cases, not a restatement of the types.

## 2. Names reveal intention
- A name should answer "what is this and in what unit?": `timeout_seconds`, not
  `t`; `raw_sales`, not `df2`.
- Booleans read as questions: `is_valid`, `has_orders`, `should_retry`.
- Functions are verbs (`compute_total`), values are nouns (`total`).
- No abbreviations that aren't universal; no single letters except short-lived
  loop indices and math (`i`, `x`, `y`).

## 3. Pick the right data structure
The structure is documentation in itself — it tells the reader the access
pattern. Choose deliberately:
- Membership / dedup → `set` (JS `Set`).
- Keyed lookup → `dict` (JS `Map` when keys aren't strings or order matters).
- A fixed record of named fields → `dataclass`/`NamedTuple` (TS `interface`/type),
  not a bare tuple or loose object.
- Large sequential data → generator/iterator, not a materialized list.
- An enumerable set of choices → `Enum`, not magic strings.
Reaching for a list when a set or dict fits is a smell worth flagging.

## 4. Comments explain *why*, not *what*
The code says what it does; a comment earns its place by explaining a non-obvious
reason, tradeoff, or gotcha. Delete comments that restate the code. Never leave
commented-out blocks — that's what git is for.

## 5. Module / file headers
Each module starts with a one-line summary of its responsibility. If a file has
no single clear responsibility, that's a sign it should be split.

## Scope
Document as you write — not as a separate pass. Don't over-document trivial
private helpers, but anything exported or reused gets a full docstring.
# Extra pitfalls (session-captured)

## LLM-extracted fields can be lists → openpyxl `Cannot convert [] to Excel`

When a generator script pulls structured fields from a field-extraction JSONL (e.g. the `literature-review-pipeline` / `literature-review-pipeline` focus-field JSONL), some fields are **JSON lists**, not strings — e.g. `key_equations`, `governing_params`, sometimes `key_equations` is a list of 5–10 formula strings and `governing_params` a list of parameter names.

openpyxl rejects **any** list/dict value in a cell:

```
ValueError: Cannot convert [] to Excel
```

even for a non-empty list. A real session: a 36-row `Data_Tables` sheet (36 papers × 16 cols, focus-field columns first) crashed exactly on this during `ws.append(row)`.

**Fix — flatten before appending.** Add a helper and apply it to every cell that comes from an extracted field:

```python
def flatten(v, default="not stated"):
    if v is None:
        return default
    if isinstance(v, (list, tuple)):
        s = "; ".join(str(x) for x in v if str(x).strip())
        return s if s else default
    s = str(v).strip()
    return s if s else default
```

```python
row = [i, title, year] + [flatten(f.get(k)) for k, _ in ALL_COLS]
ws.append(row)
```

Also guard the **Equations** expansion loop (which iterates `key_equations`) — if a single record stored it as a bare string, wrap it: `eqs = f.get("key_equations") or []; if isinstance(eqs, str): eqs = [eqs]`.

## Verification: scan for leaked list/dict cells after building

```python
from openpyxl import load_workbook
wb = load_workbook("out.xlsx")
bad = sum(1 for ws in wb for r in ws.iter_rows() for c in r
          if isinstance(c.value, (list, dict)))
assert bad == 0
```

## Also check: language purity for a foreign-supervisor deliverable

If the deliverable must be all-English for a non-Chinese reader (e.g. a UK supervisor), scan every cell for CJK before sending:

```python
import re
cn = sum(1 for ws in wb for r in ws.iter_rows() for c in r
         if isinstance(c.value, str) and re.search(r"[\u4e00-\u9fff]", c.value))
assert cn == 0
```

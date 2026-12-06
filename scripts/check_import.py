"""Check an import folder before running Ceiling on it.

    .venv/bin/python scripts/check_import.py my-program
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import dataset  # noqa: E402

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    errors, warnings = dataset.check(sys.argv[1])
    for e in errors:
        print("ERROR  ", e)
    for w in warnings:
        print("WARNING", w)
    if errors:
        sys.exit(f"\n{len(errors)} error(s): fix these, then run this check again.")
    p = dataset.load(sys.argv[1])
    print(f"\nOK: {p['terms']['insurer']} / {p['terms']['mga']}, months {', '.join(p['months'])}"
          + (f", {len(warnings)} warning(s)" if warnings else "") + ".")
    print(f"Start Ceiling on it:  CEILING_DATA_DIR={sys.argv[1]} .venv/bin/uvicorn app.main:app --port 8000")

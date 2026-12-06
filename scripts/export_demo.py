"""Write the built-in demo (Harbor Insurance / Coastline MGA, Jan-Mar 2026) as an import folder.

    .venv/bin/python scripts/export_demo.py my-program

The result is a complete, valid example of the format in docs/IMPORT.md: open the CSVs to see every column,
then replace them with your own. Run with CEILING_DATA_DIR=my-program and you get the demo, from files.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import demo_data  # noqa: E402


def export(folder) -> Path:
    root = Path(folder)
    root.mkdir(parents=True, exist_ok=True)
    terms = {**demo_data.TERMS, "insurer_short": "Harbor", "mga_short": "Coastline", "analyst": "Maya"}
    (root / "terms.json").write_text(json.dumps(terms, indent=2) + "\n")
    for m in demo_data.MONTHS:
        demo_data.write_month(root, m)
    return root


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(f"Wrote the demo program to {export(sys.argv[1])}")

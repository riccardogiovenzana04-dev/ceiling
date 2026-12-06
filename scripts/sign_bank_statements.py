"""Sign the bank statements in an import folder, so Ceiling accepts them.

    .venv/bin/python scripts/sign_bank_statements.py my-program

In production the bank signs each statement with a key the MGA never holds, and Ceiling only trusts what
verifies. With your own CSVs there's no bank connection, so you sign them yourself with BANK_FEED_KEY
(from .env). Ceiling then shows them as "self-signed for testing, not from the bank": the signature proves
the file wasn't changed after you signed it, not that a bank sent it.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import dataset, signing  # noqa: E402,F401  (dataset loads .env)


def sign_folder(folder) -> list:
    feed = Path(folder) / "bank-feed"
    signed = []
    for p in sorted(feed.glob("*.csv")):
        (feed / (p.name + ".sig")).write_text(signing.sign(p.read_bytes(), signing.bank_key()))
        signed.append(p.name)
    return signed


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    done = sign_folder(sys.argv[1])
    if not done:
        sys.exit(f"No bank statements found in {Path(sys.argv[1]) / 'bank-feed'} (expected YYYY-MM.csv files)")
    print("Signed " + ", ".join(done) + " with BANK_FEED_KEY. Shown as self-signed test data, not from the bank.")

"""Print a seeded demo dataset summary.

Equivalent to ``python -m orderhub.cli demo`` but callable directly:

    python scripts/seed_demo.py
"""

from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from orderhub.cli import run_demo  # noqa: E402


def main() -> int:
    print(json.dumps(run_demo(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

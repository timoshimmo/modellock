"""Emit a reproducible synthetic trial, with no keys or signatures."""

import json
import sys
from .rehearse import Denied, rehearse

if __name__ == "__main__":
    try:
        print(json.dumps(rehearse(), sort_keys=True, indent=2))
    except Denied as exc:
        print(f"Denied: {exc}", file=sys.stderr)
        raise SystemExit(2)

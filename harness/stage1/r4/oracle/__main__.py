import argparse
from pathlib import Path

from .audit import CASES, DEFAULT, audit


parser = argparse.ArgumentParser(
    description="Compare the two archived Atrium 01 stills."
)
parser.add_argument("run", type=Path, nargs="?", default=DEFAULT)
run = parser.parse_args().run
exit_code = 0
for case in CASES:
    result = audit(run, case)
    print(case.name, *(f"{key}={status}" for key, status in result.items()))
    if set(result.values()) != {"MATCH"}:
        exit_code = 1
raise SystemExit(exit_code)

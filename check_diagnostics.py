"""Compare Pyrefly's JSON output with expectations beside the examples."""

import json
from collections import Counter
from pathlib import Path
import subprocess

# A line with no marker must have no diagnostics. Missed errors are marked
# explicitly so improvements can be distinguished from new regressions.
expected = Counter()
missed = false_positives = revealed = 0
for path in Path("examples").rglob("*.py"):
    for number, line in enumerate(path.read_text().splitlines(), 1):
        _, marker, value = line.partition("# check: ")
        if marker:
            if value == "missed":
                missed += 1
                continue
            if value.startswith("false-positive "):
                false_positives += 1
                value = value.removeprefix("false-positive ")
            expected[path.as_posix(), number, value] += 1

run = subprocess.run(["pyrefly", "check", "--output-format", "json"],
                     stdout=subprocess.PIPE, text=True)
if run.returncode not in (0, 1):
    raise SystemExit(run.returncode)

actual = Counter()
for item in json.loads(run.stdout)["errors"]:
    path = Path(item["path"]).resolve().relative_to(Path.cwd())
    value = item["name"]
    if value == "reveal-type":
        revealed += 1
        value = item["description"]
    actual[path.as_posix(), item["line"], value] += 1
    if (path.as_posix(), item["line"], value) not in expected:
        print(item["description"])

for label, diff in [("Missing", expected - actual), ("Unexpected", actual - expected)]:
    for path, number, value in diff.elements():
        print(f"{label} {path}:{number} {value}")
if actual != expected or not expected:
    raise SystemExit("Pyrefly results differ from the documented baseline")
print(f"Matched {actual.total()} Pyrefly diagnostics.\n")
print(f"- {actual.total() - revealed} errors including {false_positives} known false positives")
print(f"- {revealed} revealed types")
print(f"- {missed} additional expressions marked as missed errors")

"""Reproduce the Appendix C numerical checks and compare with reference JSON."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

SUITES = (
    ("dilation/verify_new_word.py", "verify_new_word.json", False),
    ("dilation/check_2022_dilation.py", "check_2022_dilation.json", True),
    ("geometry/check_strengthening.py", "new_checks.json", False),
    ("geometry/shortest_stage.py", "shortest_stage.json", False),
    ("narrow/check.py", "checks.json", False),
    ("narrow/verify_span.py", "test_results.json", True),
    ("narrow/dilation.py", "dilation_results.json", True),
    ("wide/check_bounds.py", "checks.json", False),
    ("wide/independent_oracle.py", "independent_results.json", False),
)


def main():
    if not __debug__:
        raise SystemExit("Enable assertions: unset PYTHONOPTIMIZE and omit -O.")
    if sys.version_info < (3, 10):
        raise SystemExit("Python 3.10 or newer is required.")
    root = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory() as work:
        destination = Path(work)
        for group in sorted({Path(script).parent for script, _, _ in SUITES}):
            shutil.copytree(root / group, destination / group, ignore=shutil.ignore_patterns("__pycache__", "*.json"))
        for script, filename, reads_stdout in SUITES:
            path = destination / script
            proc = subprocess.run([sys.executable, "-B", str(path)], cwd=path.parent,
                                  text=True, stdout=subprocess.PIPE, check=True)
            output = proc.stdout if reads_stdout else (path.parent / filename).read_text()
            expected = root / "expected" / Path(script).parent / filename
            if json.loads(output) != json.loads(expected.read_text()):
                raise SystemExit(f"FAIL {script}: output differs from {expected.relative_to(root)}")
            print(f"PASS {script}", flush=True)


if __name__ == "__main__":
    main()

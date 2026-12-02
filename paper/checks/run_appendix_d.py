"""Reproduce the exact arithmetic and finite certificates in Appendix D."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SUITES = (
    ("strict_rounding", "check_strict", "results"),
    ("strict_rounding", "check_periods", "period_results"),
    ("strict_rounding", "missing_markers", "missing_markers"),
    ("strict_rounding", "check_rigidity", "rigidity"),
    ("geometry", "check_roundtrips", "roundtrips"),
    ("geometry", "check_gap_charge", "gap_charge"),
    ("dilation", "check_constructions", "arithmetic"),
    ("dilation", "check_charge", "charge_certificate"),
    ("dilation", "check_strict", "strict_geometry"),
    ("dilation", "check_wide_charge", "wide_charge"),
    ("dilation", "check_real_operands", "real_operands"),
    ("dilation", "derive_pipeline", "pipeline"),
    ("dilation", "check_tight_corridor", "tight_corridor"),
    ("dilation", "verify_search", "search"),
    ("dilation", "verify_strict_search", "strict_search"),
)


def main():
    if sys.version_info < (3, 10) or not __debug__:
        raise SystemExit("Use Python 3.10+ without -O or PYTHONOPTIMIZE.")
    if not shutil.which("clang++"):
        raise SystemExit("The two finite-state searches require clang++ with C++17.")
    here = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory() as work:
        scratch = Path(work) / "appendix_d"
        shutil.copytree(here / "appendix_d", scratch)
        for group, script, result in SUITES:
            path = scratch / group
            subprocess.run([sys.executable, "-B", script + ".py"], cwd=path,
                           stdout=subprocess.PIPE, text=True, check=True)
            actual = json.loads((path / (result + ".json")).read_text())
            expected = here / "expected" / "appendix_d" / group / (result + ".json")
            if actual != json.loads(expected.read_text()):
                raise SystemExit(f"FAIL {group}/{script}.py differed from {result}.json")
            print(f"PASS {group}/{script}.py", flush=True)


if __name__ == "__main__":
    main()

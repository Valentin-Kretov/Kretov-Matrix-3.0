"""Run from any directory. Write generated tables and build products only in a temporary directory."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUITES = {
    "audit": ["separator", "independent", "audit"],
    "phase_lab": ["census", "phase_check", "dynamics_check", "controls"],
    "vortex": ["check", "controls", "faults"],
    "rtl": ["rtl_test"],
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=[*SUITES, "all"], nargs="?", default="all")
    parser.add_argument(
        "--tables", type=Path, help="New directory for walls.csv and starts.csv"
    )
    args = parser.parse_args()
    if args.tables:
        args.tables.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, PYTHONPATH=str(ROOT), PYTHONHASHSEED="0")
    with tempfile.TemporaryDirectory() as tmp:
        for suite, files in SUITES.items():
            if args.suite not in ("all", suite):
                continue
            work = Path(tmp) / suite
            shutil.copytree(HERE / suite, work)

            def run(cmd):
                print("Running", suite, *cmd, flush=True)
                subprocess.run(cmd, cwd=work, env=env, check=True)

            for file in files:
                run([sys.executable, "-B", file + ".py"])
            if suite == "rtl":
                run([os.environ.get("YOSYS", "yosys"), "-s", "synth.ys"])
            if args.tables:
                for name in ("walls.csv", "starts.csv"):
                    if (work / name).exists():
                        shutil.copy(work / name, args.tables)
    print("PASS", args.suite)


if __name__ == "__main__":
    main()

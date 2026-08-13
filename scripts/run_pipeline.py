"""Run end-to-end analyst workflow for the project."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def run_step(project_root: Path, script_path: str) -> None:
    full_path = project_root / script_path
    cmd = [sys.executable, str(full_path)]
    print(f"Running: {script_path}")
    result = subprocess.run(cmd, cwd=project_root, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"Step failed: {script_path}")


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]

    steps = [
        "scripts/generate_synthetic_data.py",
        "scripts/clean_and_prepare.py",
        "scripts/build_sqlite_db.py",
        "scripts/run_sql_analysis.py",
        "scripts/run_python_analysis.py",
        "scripts/export_dashboard_data.py",
    ]

    for step in steps:
        run_step(project_root, step)

    print("Pipeline completed successfully.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Mirror of History - entry point.

Runs the export pipeline with the current Python interpreter.
All command-line arguments are passed through, e.g.:
    python run_mirror.py --target-date 2023-02-20
    python run_mirror.py --show-dates
"""

import subprocess
import sys
from pathlib import Path

SCRIPT_PATH = Path(__file__).parent / "sql" / "05_output" / "01_export_mirror_results_enhanced.py"

if __name__ == "__main__":
    result = subprocess.run([sys.executable, str(SCRIPT_PATH)] + sys.argv[1:])
    sys.exit(result.returncode)

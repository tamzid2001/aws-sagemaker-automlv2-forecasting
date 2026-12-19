#!/usr/bin/env python3
"""List and generate Terraform JSON for every object in this pinned provider."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run
if __name__ == "__main__":
    run(Path(__file__).resolve().parent)

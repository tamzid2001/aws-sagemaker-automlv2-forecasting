#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data kakaocloud_beyond_load_balancers."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'kakaocloud_beyond_load_balancers', 'data-beyond-000.json')

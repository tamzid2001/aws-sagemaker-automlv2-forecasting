#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data volcengine_tls_check_points."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'volcengine_tls_check_points', 'data-tls-000.json')

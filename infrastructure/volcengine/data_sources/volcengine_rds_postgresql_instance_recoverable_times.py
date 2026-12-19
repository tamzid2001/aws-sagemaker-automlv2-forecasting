#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data volcengine_rds_postgresql_instance_recoverable_times."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'volcengine_rds_postgresql_instance_recoverable_times', 'data-rds-000.json')

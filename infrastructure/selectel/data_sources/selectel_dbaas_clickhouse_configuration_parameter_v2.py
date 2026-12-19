#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data selectel_dbaas_clickhouse_configuration_parameter_v2."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'selectel_dbaas_clickhouse_configuration_parameter_v2', 'data-dbaas-000.json')

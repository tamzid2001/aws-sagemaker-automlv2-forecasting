#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for data databricks_workspace_iam_external_service_principal_v2."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'databricks_workspace_iam_external_service_principal_v2', 'data-workspace-000.json')

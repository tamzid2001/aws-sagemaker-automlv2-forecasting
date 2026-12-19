#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource yandex_iam_workload_identity_oidc_federation_iam_binding."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'yandex_iam_workload_identity_oidc_federation_iam_binding', 'resource-iam-000.json')

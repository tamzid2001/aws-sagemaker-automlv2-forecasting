#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for resource huaweicloud_cce_cluster_pod_identity_association."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'huaweicloud_cce_cluster_pod_identity_association', 'resource-cce-000.json')

#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for data huaweicloud_kms_parameters_for_import."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'huaweicloud_kms_parameters_for_import', 'data-kms-000.json')

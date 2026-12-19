#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource grafana_apps_productactivation_k8so11yconfig_v1alpha1."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'grafana_apps_productactivation_k8so11yconfig_v1alpha1', 'resource-apps-000.json')

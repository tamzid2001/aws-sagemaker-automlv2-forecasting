#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for data vultr_kubernetes_kubeconfig."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'vultr_kubernetes_kubeconfig', 'data-kubernetes-000.json')

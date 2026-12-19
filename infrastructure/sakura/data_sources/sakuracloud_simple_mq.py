#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data sakuracloud_simple_mq."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'sakuracloud_simple_mq', 'data-simple-000.json')

#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data volcengine_alb_listener_domain_extensions."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'volcengine_alb_listener_domain_extensions', 'data-alb-000.json')

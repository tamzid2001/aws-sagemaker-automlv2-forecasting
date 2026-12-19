#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource volcengine_waf_instance_ctl."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'volcengine_waf_instance_ctl', 'resource-waf-000.json')

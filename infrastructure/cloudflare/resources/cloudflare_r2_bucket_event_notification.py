#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for resource cloudflare_r2_bucket_event_notification."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'cloudflare_r2_bucket_event_notification', 'resource-r2-000.json')

#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for data yandex_lockbox_secret_version_entry."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'yandex_lockbox_secret_version_entry', 'data-lockbox-000.json')

#!/usr/bin/env python3
"""Offline schema and Terraform JSON generator for resource ctyun_ecs_backup_policy_bind_instances."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'ctyun_ecs_backup_policy_bind_instances', 'resource-ecs-000.json')

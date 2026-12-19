#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for data databricks_ai_gateway_model_provider_services."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'databricks_ai_gateway_model_provider_services', 'data-ai-000.json')

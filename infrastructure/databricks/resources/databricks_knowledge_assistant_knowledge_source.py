#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for resource databricks_knowledge_assistant_knowledge_source."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'resource', 'databricks_knowledge_assistant_knowledge_source', 'resource-knowledge-000.json')

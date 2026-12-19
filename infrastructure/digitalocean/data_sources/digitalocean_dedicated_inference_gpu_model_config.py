#!/usr/bin/env python3
"""Offline schema and Terraform configuration generator for data digitalocean_dedicated_inference_gpu_model_config."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run

if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], 'data', 'digitalocean_dedicated_inference_gpu_model_config', 'data-dedicated-000.json')

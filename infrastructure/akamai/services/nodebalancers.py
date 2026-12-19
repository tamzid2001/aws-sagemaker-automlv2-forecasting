#!/usr/bin/env python3
"""Explore and generate code for Akamai Cloud Computing (Linode) naming family nodebalancers."""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / "expanded-tools"))
from tf_catalog import run
if __name__ == "__main__":
    run(Path(__file__).resolve().parents[1], family='nodebalancers')

"""gcp area120tables provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'gcp'
SERVICE = {'docs': 'https://support.google.com/area120-tables/answer/10011390',
 'id': 'area120tables',
 'inventory': 'tables.list',
 'required': [],
 'root': 'https://area120tables.googleapis.com/',
 'title': 'Area120 Tables API',
 'version': 'v1alpha1'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

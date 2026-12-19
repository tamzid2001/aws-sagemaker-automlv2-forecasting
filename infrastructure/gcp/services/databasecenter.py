"""gcp databasecenter provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'gcp'
SERVICE = {'docs': 'https://docs.cloud.google.com/database-center/docs/overview',
 'id': 'databasecenter',
 'inventory': None,
 'required': [],
 'root': 'https://databasecenter.googleapis.com/',
 'title': 'Database Center API',
 'version': 'v1beta'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

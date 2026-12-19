"""gcp marketingplatformadmin provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'gcp'
SERVICE = {'docs': 'https://developers.google.com/analytics/devguides/config/gmp/v1',
 'id': 'marketingplatformadmin',
 'inventory': 'organizations.list',
 'required': [],
 'root': 'https://marketingplatformadmin.googleapis.com/',
 'title': 'Google Marketing Platform Admin API',
 'version': 'v1alpha'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

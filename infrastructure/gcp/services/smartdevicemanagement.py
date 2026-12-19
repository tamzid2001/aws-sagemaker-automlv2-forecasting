"""gcp smartdevicemanagement provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'gcp'
SERVICE = {'docs': 'https://developers.google.com/nest/device-access',
 'id': 'smartdevicemanagement',
 'inventory': 'enterprises.devices.list',
 'required': ['parent'],
 'root': 'https://smartdevicemanagement.googleapis.com/',
 'title': 'Smart Device Management API',
 'version': 'v1'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

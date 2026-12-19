"""gcp identitytoolkit provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'gcp'
SERVICE = {'docs': 'https://developers.google.com/identity-toolkit/v3/',
 'id': 'identitytoolkit',
 'inventory': None,
 'required': [],
 'root': 'https://www.googleapis.com/',
 'title': 'Google Identity Toolkit API',
 'version': 'v3'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

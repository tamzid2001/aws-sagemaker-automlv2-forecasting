"""gcp dfareporting provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'gcp'
SERVICE = {'docs': 'https://developers.google.com/doubleclick-advertisers/',
 'id': 'dfareporting',
 'inventory': 'userProfiles.list',
 'required': [],
 'root': 'https://dfareporting.googleapis.com/',
 'title': 'Campaign Manager 360 API',
 'version': 'v5'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

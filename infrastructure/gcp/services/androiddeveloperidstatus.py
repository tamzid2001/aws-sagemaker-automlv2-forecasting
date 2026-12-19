"""gcp androiddeveloperidstatus provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'gcp'
SERVICE = {'docs': 'https://developer.android.com/developer-verification/guides/check-registration-status',
 'id': 'androiddeveloperidstatus',
 'inventory': None,
 'required': [],
 'root': 'https://androiddeveloperidstatus.googleapis.com/',
 'title': 'Android Developer ID Status API',
 'version': 'v1'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

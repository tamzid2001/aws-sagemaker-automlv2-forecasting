"""gcp orgpolicy provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'gcp'
SERVICE = {'docs': 'https://cloud.google.com/orgpolicy/docs/reference/rest/index.html',
 'id': 'orgpolicy',
 'inventory': 'folders.constraints.list',
 'required': ['parent'],
 'root': 'https://orgpolicy.googleapis.com/',
 'title': 'Organization Policy API',
 'version': 'v2'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

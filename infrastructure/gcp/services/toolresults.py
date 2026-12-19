"""gcp toolresults provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'gcp'
SERVICE = {'docs': 'https://firebase.google.com/docs/test-lab/',
 'id': 'toolresults',
 'inventory': 'projects.histories.list',
 'required': ['projectId'],
 'root': 'https://toolresults.googleapis.com/',
 'title': 'Cloud Tool Results API',
 'version': 'v1beta3'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

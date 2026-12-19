"""gcp analyticsadmin provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'gcp'
SERVICE = {'docs': 'http://code.google.com/apis/analytics/docs/mgmt/home.html',
 'id': 'analyticsadmin',
 'inventory': 'accountSummaries.list',
 'required': [],
 'root': 'https://analyticsadmin.googleapis.com/',
 'title': 'Google Analytics Admin API',
 'version': 'v1beta'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

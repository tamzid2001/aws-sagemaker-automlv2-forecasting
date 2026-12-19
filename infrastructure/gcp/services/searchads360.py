"""gcp searchads360 provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'gcp'
SERVICE = {'docs': 'https://developers.google.com/search-ads/reporting',
 'id': 'searchads360',
 'inventory': 'customers.listAccessibleCustomers',
 'required': [],
 'root': 'https://searchads360.googleapis.com/',
 'title': 'Search Ads 360 Reporting API',
 'version': 'v23'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

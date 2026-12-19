"""oci osub_usage provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'ComputedUsageClient',
              'inventory': 'list_computed_usage_aggregateds',
              'required': ['compartment_id', 'subscription_id', 'time_from', 'time_to']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'osub_usage',
 'title': 'Osub Usage'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

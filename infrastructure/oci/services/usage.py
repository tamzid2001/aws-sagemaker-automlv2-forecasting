"""oci usage provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'ResourcesClient',
              'inventory': 'list_resource_quota',
              'required': ['service_name', 'compartment_id']},
             {'class': 'RewardsClient',
              'inventory': 'list_redeemable_users',
              'required': ['tenancy_id', 'subscription_id']},
             {'class': 'UsagelimitsClient',
              'inventory': 'list_usage_limits',
              'required': ['compartment_id', 'subscription_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'usage',
 'title': 'Usage'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

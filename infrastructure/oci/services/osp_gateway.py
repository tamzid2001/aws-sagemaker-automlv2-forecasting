"""oci osp_gateway provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'AddressRuleServiceClient', 'inventory': None, 'required': []},
             {'class': 'AddressServiceClient', 'inventory': None, 'required': []},
             {'class': 'InvoiceServiceClient',
              'inventory': 'list_invoices',
              'required': ['osp_home_region', 'compartment_id']},
             {'class': 'SubscriptionServiceClient',
              'inventory': 'list_subscriptions',
              'required': ['osp_home_region', 'compartment_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'osp_gateway',
 'title': 'Osp Gateway'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

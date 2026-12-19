"""oci oci_product_catalog provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'ProductAdminClient', 'inventory': 'list_admin_products', 'required': []},
             {'class': 'ProductClient', 'inventory': 'list_products', 'required': []},
             {'class': 'ProductInternalClient',
              'inventory': 'list_internal_products',
              'required': ['compartment_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'oci_product_catalog',
 'title': 'Oci Product Catalog'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

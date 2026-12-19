"""oci identity provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'IdentityClient',
              'inventory': 'list_allowed_domain_license_types',
              'required': []}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'identity',
 'title': 'Identity'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

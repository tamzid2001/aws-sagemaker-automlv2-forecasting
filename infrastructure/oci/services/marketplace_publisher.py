"""oci marketplace_publisher provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'AdministratorArtifactClient', 'inventory': None, 'required': []},
             {'class': 'AdministratorPublisherClient', 'inventory': None, 'required': []},
             {'class': 'MarketplaceAdministratorClient',
              'inventory': 'list_admin_artifacts',
              'required': []},
             {'class': 'MarketplacePublisherClient',
              'inventory': 'list_artifacts',
              'required': ['compartment_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'marketplace_publisher',
 'title': 'Marketplace Publisher'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

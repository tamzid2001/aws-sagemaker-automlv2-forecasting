"""oci oda provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'ManagementClient',
              'inventory': 'list_authentication_providers',
              'required': ['oda_instance_id']},
             {'class': 'OdaClient',
              'inventory': 'list_oda_instance_attachments',
              'required': ['oda_instance_id']},
             {'class': 'OdapackageClient', 'inventory': 'list_packages', 'required': []}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'oda',
 'title': 'Oda'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

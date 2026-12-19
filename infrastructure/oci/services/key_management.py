"""oci key_management provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'EkmClient',
              'inventory': 'list_ekms_private_endpoints',
              'required': ['compartment_id']},
             {'class': 'KmsCryptoClient', 'inventory': None, 'required': []},
             {'class': 'KmsHsmClusterClient',
              'inventory': 'list_hsm_clusters',
              'required': ['compartment_id']},
             {'class': 'KmsManagementClient',
              'inventory': 'list_key_versions',
              'required': ['key_id']},
             {'class': 'KmsVaultClient',
              'inventory': 'list_vault_replicas',
              'required': ['vault_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'key_management',
 'title': 'Key Management'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

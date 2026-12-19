"""oci dbmulticloud provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'DbMulticloudAwsProviderClient',
              'inventory': 'list_oracle_db_aws_identity_connectors',
              'required': ['compartment_id']},
             {'class': 'DbMulticloudGCPProviderClient',
              'inventory': 'list_oracle_db_gcp_identity_connectors',
              'required': ['compartment_id']},
             {'class': 'MultiCloudResourceDiscoveryClient',
              'inventory': 'list_multi_cloud_resource_discoveries',
              'required': ['compartment_id']},
             {'class': 'OracleDBAzureBlobContainerClient',
              'inventory': 'list_oracle_db_azure_blob_containers',
              'required': ['compartment_id']},
             {'class': 'OracleDBAzureBlobMountClient',
              'inventory': 'list_oracle_db_azure_blob_mounts',
              'required': ['compartment_id']},
             {'class': 'OracleDBAzureConnectorClient',
              'inventory': 'list_oracle_db_azure_connectors',
              'required': ['compartment_id']},
             {'class': 'OracleDbAzureKeyClient',
              'inventory': 'list_oracle_db_azure_keys',
              'required': ['compartment_id']},
             {'class': 'OracleDbAzureVaultAssociationClient',
              'inventory': 'list_oracle_db_azure_vault_associations',
              'required': ['compartment_id']},
             {'class': 'OracleDbAzureVaultClient',
              'inventory': 'list_oracle_db_azure_vaults',
              'required': ['compartment_id']},
             {'class': 'WorkRequestClient',
              'inventory': 'list_work_request_errors',
              'required': ['work_request_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'dbmulticloud',
 'title': 'Dbmulticloud'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

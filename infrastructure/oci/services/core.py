"""oci core provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'BlockstorageClient',
              'inventory': 'list_block_volume_replicas',
              'required': []},
             {'class': 'ComputeClient', 'inventory': 'list_app_catalog_listings', 'required': []},
             {'class': 'ComputeManagementClient',
              'inventory': 'list_cluster_networks',
              'required': ['compartment_id']},
             {'class': 'VirtualNetworkClient',
              'inventory': 'list_allowed_peer_regions_for_remote_peering',
              'required': []}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'core',
 'title': 'Core'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

"""oci ocvp provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'ByolAllocationClient',
              'inventory': 'list_byol_allocations',
              'required': ['compartment_id']},
             {'class': 'ByolClient', 'inventory': 'list_byols', 'required': ['compartment_id']},
             {'class': 'ClusterClient', 'inventory': 'list_clusters', 'required': []},
             {'class': 'DatastoreClient', 'inventory': None, 'required': []},
             {'class': 'DatastoreClusterClient', 'inventory': None, 'required': []},
             {'class': 'EsxiHostClient', 'inventory': 'list_esxi_hosts', 'required': []},
             {'class': 'ManagementApplianceClient',
              'inventory': 'list_management_appliances',
              'required': ['compartment_id']},
             {'class': 'SddcClient', 'inventory': 'list_sddcs', 'required': ['compartment_id']},
             {'class': 'WorkRequestClient',
              'inventory': 'list_work_request_errors',
              'required': ['work_request_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'ocvp',
 'title': 'Ocvp'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

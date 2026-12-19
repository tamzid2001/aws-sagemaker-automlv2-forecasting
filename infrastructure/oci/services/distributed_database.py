"""oci distributed_database provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'DistributedAutonomousDbServiceClient', 'inventory': None, 'required': []},
             {'class': 'DistributedDbPrivateEndpointServiceClient',
              'inventory': None,
              'required': []},
             {'class': 'DistributedDbServiceClient', 'inventory': None, 'required': []},
             {'class': 'DistributedDbWorkRequestServiceClient',
              'inventory': 'list_work_request_errors',
              'required': ['work_request_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'distributed_database',
 'title': 'Distributed Database'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

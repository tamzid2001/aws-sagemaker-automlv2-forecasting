"""oci capacity_management provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'CapacityManagementClient',
              'inventory': 'list_occ_handover_resource_blocks',
              'required': []},
             {'class': 'DemandSignalClient',
              'inventory': 'list_occm_capacity_move_requests',
              'required': []}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'capacity_management',
 'title': 'Capacity Management'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

"""oci rover provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'RoverBundleClient',
              'inventory': 'list_rover_cluster_rover_bundle_requests',
              'required': ['rover_cluster_id']},
             {'class': 'RoverClusterClient',
              'inventory': 'list_rover_clusters',
              'required': ['compartment_id']},
             {'class': 'RoverEntitlementClient',
              'inventory': 'list_rover_entitlements',
              'required': ['compartment_id']},
             {'class': 'RoverNodeClient',
              'inventory': 'list_rover_nodes',
              'required': ['compartment_id']},
             {'class': 'ShapeClient', 'inventory': 'list_shapes', 'required': ['compartment_id']},
             {'class': 'WorkRequestsClient',
              'inventory': 'list_work_request_errors',
              'required': ['work_request_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'rover',
 'title': 'Rover'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

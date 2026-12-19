"""oci operator_access_control provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'AccessRequestsClient',
              'inventory': 'list_access_request_histories',
              'required': ['access_request_id']},
             {'class': 'OperatorActionsClient',
              'inventory': 'list_operator_actions',
              'required': ['compartment_id']},
             {'class': 'OperatorControlAssignmentClient',
              'inventory': 'list_operator_control_assignments',
              'required': ['compartment_id']},
             {'class': 'OperatorControlClient',
              'inventory': 'list_operator_controls',
              'required': ['compartment_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'operator_access_control',
 'title': 'Operator Access Control'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

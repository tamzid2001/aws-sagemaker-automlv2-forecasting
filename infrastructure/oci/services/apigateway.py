"""oci apigateway provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'ApiGatewayClient', 'inventory': 'list_sdks', 'required': []},
             {'class': 'DeploymentClient',
              'inventory': 'list_deployments',
              'required': ['compartment_id']},
             {'class': 'GatewayClient',
              'inventory': 'list_gateways',
              'required': ['compartment_id']},
             {'class': 'SubscribersClient',
              'inventory': 'list_subscribers',
              'required': ['compartment_id']},
             {'class': 'UsagePlansClient',
              'inventory': 'list_usage_plans',
              'required': ['compartment_id']},
             {'class': 'WorkRequestsClient',
              'inventory': 'list_work_request_errors',
              'required': ['work_request_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'apigateway',
 'title': 'Apigateway'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

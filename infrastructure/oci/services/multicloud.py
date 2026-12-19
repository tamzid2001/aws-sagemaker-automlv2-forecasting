"""oci multicloud provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'MetadataClient', 'inventory': None, 'required': []},
             {'class': 'MultiCloudsMetadataClient', 'inventory': None, 'required': []},
             {'class': 'MulticloudAlertsClient',
              'inventory': 'list_multicloud_alerts',
              'required': ['compartment_id']},
             {'class': 'MulticloudPoliciesClient',
              'inventory': 'list_multicloud_policies',
              'required': ['compartment_id']},
             {'class': 'MulticloudResourcesClient',
              'inventory': 'list_multicloud_resources',
              'required': []},
             {'class': 'MulticloudsubscriptionsClient',
              'inventory': 'list_multicloud_subscriptions',
              'required': ['compartment_id']},
             {'class': 'OmhubNetworkAnchorClient',
              'inventory': 'list_network_anchors',
              'required': []},
             {'class': 'OmhubResourceAnchorClient',
              'inventory': 'list_resource_anchors',
              'required': []}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'multicloud',
 'title': 'Multicloud'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

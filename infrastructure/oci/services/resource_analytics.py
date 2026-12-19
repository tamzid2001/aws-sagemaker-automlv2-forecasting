"""oci resource_analytics provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'MonitoredRegionClient',
              'inventory': 'list_monitored_regions',
              'required': []},
             {'class': 'ResourceAnalyticsInstanceClient',
              'inventory': 'list_resource_analytics_instances',
              'required': []},
             {'class': 'TenancyAttachmentClient',
              'inventory': 'list_tenancy_attachments',
              'required': []}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'resource_analytics',
 'title': 'Resource Analytics'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

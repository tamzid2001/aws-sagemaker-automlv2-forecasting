"""oci apm_traces provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'AttributesClient', 'inventory': None, 'required': []},
             {'class': 'QueryClient',
              'inventory': 'list_quick_picks',
              'required': ['apm_domain_id']},
             {'class': 'ScheduledQueryClient',
              'inventory': 'list_scheduled_queries',
              'required': ['apm_domain_id']},
             {'class': 'TraceClient', 'inventory': None, 'required': []}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'apm_traces',
 'title': 'Apm Traces'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

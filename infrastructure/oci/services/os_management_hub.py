"""oci os_management_hub provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'DynamicSetClient', 'inventory': 'list_dynamic_sets', 'required': []},
             {'class': 'EventClient', 'inventory': 'list_events', 'required': []},
             {'class': 'LifecycleEnvironmentClient',
              'inventory': 'list_lifecycle_environments',
              'required': []},
             {'class': 'ManagedInstanceClient',
              'inventory': 'list_managed_instances',
              'required': []},
             {'class': 'ManagedInstanceGroupClient',
              'inventory': 'list_managed_instance_groups',
              'required': []},
             {'class': 'ManagementStationClient',
              'inventory': 'list_management_stations',
              'required': []},
             {'class': 'OnboardingClient', 'inventory': 'list_profiles', 'required': []},
             {'class': 'ReportingManagedInstanceClient', 'inventory': None, 'required': []},
             {'class': 'ScheduledJobClient', 'inventory': 'list_scheduled_jobs', 'required': []},
             {'class': 'SoftwareSourceClient',
              'inventory': 'list_all_software_packages',
              'required': []},
             {'class': 'WorkRequestClient', 'inventory': 'list_work_requests', 'required': []}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'os_management_hub',
 'title': 'Os Management Hub'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

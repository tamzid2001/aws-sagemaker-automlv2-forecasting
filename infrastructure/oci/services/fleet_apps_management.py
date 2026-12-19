"""oci fleet_apps_management provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'FleetAppsManagementAdminClient',
              'inventory': 'list_compliance_policies',
              'required': []},
             {'class': 'FleetAppsManagementCatalogClient',
              'inventory': 'list_catalog_items',
              'required': ['compartment_id']},
             {'class': 'FleetAppsManagementClient', 'inventory': 'list_fleets', 'required': []},
             {'class': 'FleetAppsManagementMaintenanceWindowClient',
              'inventory': 'list_maintenance_windows',
              'required': []},
             {'class': 'FleetAppsManagementOperationsClient',
              'inventory': 'list_patches',
              'required': []},
             {'class': 'FleetAppsManagementProvisionClient',
              'inventory': 'list_provisions',
              'required': []},
             {'class': 'FleetAppsManagementRunbooksClient',
              'inventory': 'list_runbook_versions',
              'required': []},
             {'class': 'FleetAppsManagementWorkRequestClient',
              'inventory': 'list_work_requests',
              'required': []}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'fleet_apps_management',
 'title': 'Fleet Apps Management'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

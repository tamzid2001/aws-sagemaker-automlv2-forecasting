"""oci database_management provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'DbManagementClient',
              'inventory': 'list_cloud_asm_instances',
              'required': []},
             {'class': 'DiagnosabilityClient',
              'inventory': 'list_alert_logs',
              'required': ['managed_database_id']},
             {'class': 'ManagedMySqlDatabasesClient',
              'inventory': 'list_high_availability_members',
              'required': ['managed_my_sql_database_id']},
             {'class': 'PerfhubClient', 'inventory': None, 'required': []},
             {'class': 'SqlTuningClient',
              'inventory': 'list_sql_tuning_advisor_tasks',
              'required': ['managed_database_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'database_management',
 'title': 'Database Management'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

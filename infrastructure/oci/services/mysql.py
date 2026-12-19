"""oci mysql provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'BlueGreenDeploymentsClient',
              'inventory': 'list_blue_green_deployments',
              'required': ['compartment_id']},
             {'class': 'ChannelsClient',
              'inventory': 'list_channels',
              'required': ['compartment_id']},
             {'class': 'DbBackupsClient',
              'inventory': 'list_backups',
              'required': ['compartment_id']},
             {'class': 'DbSystemClient',
              'inventory': 'list_db_systems',
              'required': ['compartment_id']},
             {'class': 'MysqlaasClient',
              'inventory': 'list_configurations',
              'required': ['compartment_id']},
             {'class': 'ReplicasClient',
              'inventory': 'list_replicas',
              'required': ['compartment_id']},
             {'class': 'WorkRequestsClient',
              'inventory': 'list_work_request_errors',
              'required': ['work_request_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'mysql',
 'title': 'Mysql'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

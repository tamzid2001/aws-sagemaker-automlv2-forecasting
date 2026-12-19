"""oci opensearch provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'OpensearchClusterBackupClient',
              'inventory': 'list_opensearch_cluster_backups',
              'required': ['compartment_id']},
             {'class': 'OpensearchClusterClient',
              'inventory': 'list_opensearch_cluster_shapes',
              'required': ['compartment_id']},
             {'class': 'OpensearchClusterPipelineClient',
              'inventory': 'list_opensearch_cluster_pipelines',
              'required': ['compartment_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'opensearch',
 'title': 'Opensearch'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

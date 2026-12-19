"""oci generative_ai_data provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'EnrichmentJobClient',
              'inventory': 'list_enrichment_jobs',
              'required': ['semantic_store_id', 'compartment_id']},
             {'class': 'GenerateSqlClient', 'inventory': None, 'required': []}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'generative_ai_data',
 'title': 'Generative Ai Data'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

"""oci redis provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'OciCacheBackupClient',
              'inventory': 'list_oci_cache_backups',
              'required': []},
             {'class': 'OciCacheConfigSetClient',
              'inventory': 'list_oci_cache_config_sets',
              'required': []},
             {'class': 'OciCacheDefaultConfigSetClient',
              'inventory': 'list_oci_cache_default_config_sets',
              'required': ['compartment_id']},
             {'class': 'OciCacheEngineOptionsClient',
              'inventory': 'list_oci_cache_engine_options',
              'required': ['compartment_id']},
             {'class': 'OciCacheUserClient', 'inventory': 'list_oci_cache_users', 'required': []},
             {'class': 'RedisClusterClient', 'inventory': 'list_redis_clusters', 'required': []},
             {'class': 'RedisIdentityClient', 'inventory': None, 'required': []}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'redis',
 'title': 'Redis'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

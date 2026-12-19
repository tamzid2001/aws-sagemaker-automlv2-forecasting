"""azure Microsoft.Cache provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'azure'
SERVICE = {'docs': 'https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-services-resource-providers',
 'id': 'Microsoft.Cache',
 'title': 'Azure Managed Redis and Azure Cache for Redis Note: Azure Cache for Redis is being '
          'retired. For more information, see Azure Cache for Redis retirement FAQ .'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

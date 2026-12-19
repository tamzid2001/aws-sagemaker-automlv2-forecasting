"""aws agent-registry-control provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'aws'
SERVICE = {'api_version': '2025-12-01',
 'docs': 'https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/agent-registry-control.html',
 'id': 'agent-registry-control',
 'inventory': 'ListPublisherAssociations',
 'operations': 26,
 'required': [],
 'title': 'Agent Registry Control'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

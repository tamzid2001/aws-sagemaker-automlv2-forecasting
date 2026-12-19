"""aws route53-recovery-control-config provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'aws'
SERVICE = {'api_version': '2020-11-02',
 'docs': 'https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/route53-recovery-control-config.html',
 'id': 'route53-recovery-control-config',
 'inventory': 'ListClusters',
 'operations': 25,
 'required': [],
 'title': 'AWS Route53 Recovery Control Config'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

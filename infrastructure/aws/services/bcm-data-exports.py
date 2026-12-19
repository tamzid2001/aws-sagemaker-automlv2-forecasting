"""aws bcm-data-exports provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'aws'
SERVICE = {'api_version': '2023-11-26',
 'docs': 'https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/bcm-data-exports.html',
 'id': 'bcm-data-exports',
 'inventory': 'ListExports',
 'operations': 12,
 'required': [],
 'title': 'AWS Billing and Cost Management Data Exports'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

"""aws invoicing provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'aws'
SERVICE = {'api_version': '2024-12-01',
 'docs': 'https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/invoicing.html',
 'id': 'invoicing',
 'inventory': 'ListInvoiceUnits',
 'operations': 22,
 'required': [],
 'title': 'AWS Invoicing'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

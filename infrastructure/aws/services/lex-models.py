"""aws lex-models provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'aws'
SERVICE = {'api_version': '2017-04-19',
 'docs': 'https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/lex-models.html',
 'id': 'lex-models',
 'inventory': 'ListTagsForResource',
 'operations': 42,
 'required': ['resourceArn'],
 'title': 'Amazon Lex Model Building Service'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

"""aws kinesis-video-archived-media provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'aws'
SERVICE = {'api_version': '2017-09-30',
 'docs': 'https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/kinesis-video-archived-media.html',
 'id': 'kinesis-video-archived-media',
 'inventory': 'ListFragments',
 'operations': 6,
 'required': [],
 'title': 'Amazon Kinesis Video Streams Archived Media'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

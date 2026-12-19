"""snowflake external_volume provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'snowflake'
SERVICE = {'collections': ['ExternalVolumeCollection'],
 'docs': 'https://docs.snowflake.com/en/developer-guide/snowflake-python-api/reference/latest/index',
 'id': 'external_volume',
 'title': 'External Volume'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

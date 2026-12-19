"""oci demand_signal provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'OccDemandSignalClient',
              'inventory': 'list_occ_demand_signals',
              'required': []},
             {'class': 'OccMetricAlarmClient',
              'inventory': 'list_occ_metric_alarms',
              'required': []}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'demand_signal',
 'title': 'Demand Signal'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

"""oci governance_rules_control_plane provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'GovernanceRuleClient',
              'inventory': 'list_enforced_governance_rules',
              'required': []},
             {'class': 'WorkRequestClient', 'inventory': 'list_work_requests', 'required': []}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'governance_rules_control_plane',
 'title': 'Governance Rules Control Plane'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

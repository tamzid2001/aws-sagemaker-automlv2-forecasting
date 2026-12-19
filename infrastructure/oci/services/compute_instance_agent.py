"""oci compute_instance_agent provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'ComputeInstanceAgentClient',
              'inventory': 'list_instance_agent_commands',
              'required': ['compartment_id']},
             {'class': 'PluginClient',
              'inventory': 'list_instance_agent_plugins',
              'required': ['compartment_id', 'instanceagent_id']},
             {'class': 'PluginconfigClient',
              'inventory': 'list_instanceagent_available_plugins',
              'required': ['compartment_id', 'os_name', 'os_version']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'compute_instance_agent',
 'title': 'Compute Instance Agent'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

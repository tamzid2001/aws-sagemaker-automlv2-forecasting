"""azure Microsoft.Network provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'azure'
SERVICE = {'docs': 'https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-services-resource-providers',
 'id': 'Microsoft.Network',
 'title': 'Application Gateway Azure Bastion Azure DDoS Protection Azure DNS Azure ExpressRoute '
          'Azure Firewall Azure Front Door Service Azure Private Link Azure Route Server Load '
          'Balancer Network Watcher Traffic Manager Virtual Network Virtual Network NAT Virtual '
          'Network Manager Virtual WAN VPN Gateway'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

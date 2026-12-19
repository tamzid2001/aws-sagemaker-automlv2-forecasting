"""oci tenant_manager_control_plane provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'DomainClient', 'inventory': 'list_domains', 'required': ['compartment_id']},
             {'class': 'DomainGovernanceClient',
              'inventory': 'list_domain_governances',
              'required': ['compartment_id']},
             {'class': 'GovernanceClient', 'inventory': None, 'required': []},
             {'class': 'LinkClient', 'inventory': 'list_links', 'required': []},
             {'class': 'LinkFeaturesClient',
              'inventory': 'list_link_features',
              'required': ['compartment_id']},
             {'class': 'OrdersClient', 'inventory': None, 'required': []},
             {'class': 'OrganizationClient',
              'inventory': 'list_organization_tenancies',
              'required': ['organization_id']},
             {'class': 'RecipientInvitationClient',
              'inventory': 'list_recipient_invitations',
              'required': ['compartment_id']},
             {'class': 'SenderInvitationClient',
              'inventory': 'list_sender_invitations',
              'required': ['compartment_id']},
             {'class': 'SubscriptionClient', 'inventory': 'list_subscriptions', 'required': []},
             {'class': 'WorkRequestClient',
              'inventory': 'list_work_request_errors',
              'required': ['work_request_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'tenant_manager_control_plane',
 'title': 'Tenant Manager Control Plane'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

"""oci onesubscription provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'BillingScheduleClient',
              'inventory': 'list_billing_schedules',
              'required': ['compartment_id', 'subscription_id']},
             {'class': 'CommitmentClient',
              'inventory': 'list_commitments',
              'required': ['subscribed_service_id', 'compartment_id']},
             {'class': 'ComputedUsageClient',
              'inventory': 'list_aggregated_computed_usages',
              'required': ['compartment_id', 'subscription_id', 'time_from', 'time_to']},
             {'class': 'InvoiceSummaryClient',
              'inventory': 'list_invoiceline_computed_usages',
              'required': ['compartment_id', 'invoice_line_id']},
             {'class': 'OrganizationSubscriptionClient',
              'inventory': 'list_organization_subscriptions',
              'required': ['compartment_id']},
             {'class': 'RatecardClient',
              'inventory': 'list_rate_cards',
              'required': ['subscription_id', 'compartment_id']},
             {'class': 'SubscribedServiceClient',
              'inventory': 'list_subscribed_services',
              'required': ['compartment_id', 'subscription_id']},
             {'class': 'SubscriptionClient',
              'inventory': 'list_subscriptions',
              'required': ['compartment_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'onesubscription',
 'title': 'Onesubscription'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

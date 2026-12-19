"""oci marketplace_private_offer provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'AttachmentClient',
              'inventory': 'list_attachments',
              'required': ['offer_id']},
             {'class': 'OfferClient', 'inventory': 'list_offers', 'required': []},
             {'class': 'OfferQuoteClient', 'inventory': 'list_offer_quotes', 'required': []},
             {'class': 'QuoteAttachmentClient',
              'inventory': 'list_quote_attachments',
              'required': ['offer_quote_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'marketplace_private_offer',
 'title': 'Marketplace Private Offer'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

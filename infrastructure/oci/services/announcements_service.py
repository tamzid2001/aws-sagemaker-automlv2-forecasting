"""oci announcements_service provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'AnnouncementClient',
              'inventory': 'list_announcements',
              'required': ['compartment_id']},
             {'class': 'AnnouncementSubscriptionClient',
              'inventory': 'list_announcement_subscriptions',
              'required': ['compartment_id']},
             {'class': 'AnnouncementsPreferencesClient',
              'inventory': 'list_announcements_preferences',
              'required': ['compartment_id']},
             {'class': 'ServiceClient',
              'inventory': 'list_services',
              'required': ['compartment_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'announcements_service',
 'title': 'Announcements Service'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

"""oci generative_ai_inference provider SDK discovery and offline request planning.
Generated from the official service catalog snapshot. No cloud calls on import.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from cloud_catalog import run_service

PROVIDER = 'oci'
SERVICE = {'clients': [{'class': 'AsyncGenerativeAiInferenceClient', 'inventory': None, 'required': []},
             {'class': 'GenerativeAiInferenceClient',
              'inventory': 'list_guardrail_versions',
              'required': ['opc_compartment_id']}],
 'docs': 'https://docs.oracle.com/en-us/iaas/tools/python/latest/',
 'id': 'generative_ai_inference',
 'title': 'Generative Ai Inference'}

def main(argv=None):
    return run_service(PROVIDER, SERVICE, argv)

if __name__ == '__main__':
    sys.exit(main())

"""Conservative synthetic witnesses. Keep only fixtures accepted by the offline runtime."""
from jsonschema.exceptions import UnknownType
import api


def scalar(schema, defs):
    if '$ref' in schema:
        schema = defs.get(schema['$ref'].split('/')[-1], {})
    if schema.get('enum'):
        return schema['enum'][0]
    return {'boolean':True, 'integer':1, 'number':1}.get(schema.get('type'), 'example')


def witnesses(app, op):
    result = {}
    defs = api.package(app)[0]
    key = (app, op['method'], op['path'])
    params = {p['in']+':'+p['name']: scalar(p['schema'], defs)
              for p in op['params'] if p.get('required') or p['in']=='path'}
    body = {} if op['required'] else None
    try:
        api.draft(*key, parameters=params, body=body)
        result['draft'] = dict(parameters=params, body=body)
    except (ValueError, TypeError, UnknownType, KeyError):
        pass
    for status, formats in op['responses'].items():
        if not status.startswith('2') or not formats.get('application/json'):
            continue
        for payload in ({}, [], 'example', 1):
            try:
                api.check_response(*key, status, payload)
                result['response'] = dict(status=status, payload=payload)
                return result
            except (ValueError, TypeError, UnknownType, KeyError):
                continue
    return result

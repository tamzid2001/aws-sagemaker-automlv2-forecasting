import unittest
from decimal import Decimal as D

from .pricing import bill, line, scenario, storage, table
from .review import lookup
from .rightsizing import catalog


class PricingTests(unittest.TestCase):
    def test_every_address(self):
        rows = table('estimates.csv', 'address')
        rates = table('rates.csv', 'id')
        queries = table('pricing-research.csv', 'family')
        self.assertEqual(len(rows), 762)
        self.assertEqual(set(rows), set(catalog()))
        self.assertEqual({a.split('/')[-1] for a in rows}, set(queries))
        self.assertEqual({r['rate_id'] for r in rows.values() if r['rate_id']}, set(rates))
        for address, row in rows.items():
            with self.subTest(address=address):
                result = scenario(address, row['version'])
                if row['rate_id']:
                    rate = rates[row['rate_id']]
                    self.assertTrue(rate['source'].startswith('https://'))
                    self.assertIn(row['resource'], rate['resources'].split())
                    self.assertEqual(row['currency'], rate['currency'])
                    for key in ('before','after','savings'):
                        self.assertEqual(result[key], D(row[key]))
                    self.assertEqual(result['savings'], D(rate['rate'])*(
                        D(rate['before'])-D(rate['after'])))
                else:
                    self.assertIsNone(result['savings'])
                    self.assertEqual(row['savings'], '')
                raw, packed = int(row['json_bytes']), int(row['stored_bytes'])
                self.assertTrue(0 < packed <= raw)
                self.assertEqual(storage(raw, packed)['savings'], D(row['export_storage_usd_saved']))

    def test_bulk_quotes(self):
        inputs = [dict(address=a, version=v['version'], source='fixture',
                       currency='USD', unit='requests', before=201, after=100,
                       baseline=dict(included=100, block=100, unit_usd=3),
                       proposed=dict(minimum=2, fixed=1, unit_usd=0), overhead=4)
                  for a,v in catalog().items()]
        results = bill(inputs)
        self.assertEqual(len(results), 762)
        self.assertTrue(all(r['savings'] == -1 for r in results))
        inputs[0]['source'] = ''
        with self.assertRaises(ValueError):
            bill(inputs)

    def test_boundaries(self):
        rates = table('rates.csv', 'id')
        self.assertEqual(line(rates['wasabi'], 1, 0)['savings'], 0)
        self.assertEqual(line(rates['proxmox'], 6, 4)['savings'], 240)
        self.assertEqual(line(rates['ec2'], 730, 500)['savings'], D('9.614'))
        self.assertIsNone(line(rates['actions'], 0, 1)['percent'])
        for key, bad in [('gitlab', 1.1), ('posthog', 1000001), ('ec2', True),
                         ('r2', -1), ('ec2', float('nan')), ('langfuse', 10)]:
            with self.assertRaises(ValueError):
                line(rates[key], bad, 0)
        with self.assertRaises(ValueError):
            scenario('hashicorp/aws', 'other')
        with self.assertRaises(ValueError):
            scenario('hashicorp/ad', '0.5.0', before=10, after=1)
        self.assertEqual(lookup('hashicorp/aws')['pricing']['rate_id'], 'ec2')

    def test_storage(self):
        self.assertEqual(storage(2**30, 0, hours=1)['savings'], D('0.000027397'))
        self.assertEqual(storage(2**30, 0, remaining_gib_hours=730)['savings'], 0)
        self.assertEqual(storage(2**30, 0, remaining_gib_hours=729)['savings'], D('0.000027397'))

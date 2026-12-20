import unittest
from decimal import Decimal as D

from .pricing import bill, line, refresh, scenario, storage, table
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
                    if rate['id'] == 'larflex':
                        self.assertEqual(result['savings'], D('2.999998464'))
                    else:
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
            scenario('nitrado/ec', catalog()['nitrado/ec']['version'], before=10, after=1)
        self.assertEqual(lookup('hashicorp/aws')['pricing']['rate_id'], 'ec2')

    def test_storage(self):
        self.assertEqual(storage(2**30, 0, hours=1)['savings'], D('0.000027397'))
        self.assertEqual(storage(2**30, 0, remaining_gib_hours=730)['savings'], 0)
        self.assertEqual(storage(2**30, 0, remaining_gib_hours=729)['savings'], D('0.000027397'))

    def test_research_and_refresh(self):
        followup = table('pricing-followup.csv', 'address')
        rows = table('estimates.csv', 'address')
        self.assertEqual(len(followup), 601)
        self.assertEqual(len({a.split('/')[-1] for a in followup}), 466)
        self.assertEqual(sum(bool(r['rate_id']) for r in followup.values()), 185)
        for a, evidence in followup.items():
            self.assertIn(evidence['resource_checked'], catalog()[a]['resources'])
            if evidence['rate_id']:
                self.assertEqual(evidence['rate_id'], rows[a]['rate_id'])
                self.assertEqual(evidence['resource_checked'], rows[a]['resource'])
        for row in refresh():
            self.assertEqual({k: str(v) for k, v in row.items()}, rows[row['address']])

    def test_allowance_crossings_and_caps(self):
        rates = table('rates.csv', 'id')
        for key, included, price in [('fastna', 100, '0.12'), ('tidbrow', 25, '0.20'),
                                     ('crdb', 30, '0.50')]:
            self.assertEqual(line(rates[key], included, 0)['savings'], 0)
            self.assertEqual(line(rates[key], included+1, 0)['savings'], D(price))
            self.assertEqual(line(rates[key], 0, included+1, 1)['savings'], -1-D(price))
        self.assertEqual(line(rates['larflex'], 2678400, 2592000)['savings'], 0)
        self.assertEqual(line(rates['larflex'], 2592000, 0)['savings'], 6)
        for key, bad in [('fastna', 10001), ('s3host', 50001), ('chr', 1.5),
                         ('larflex', 1.5), ('kclab', 0.5), ('unifilab', 0.5)]:
            with self.assertRaises(ValueError):
                line(rates[key], bad, 0)

    def test_new_meters(self):
        rates = table('rates.csv', 'id')
        for key, before, after, expected in [
                ('appstream', 200, 120, '2'), ('ibmflex', 1000, 650, '3.15'),
                ('evs', 3650, 2920, '8016.86'), ('kclab', 2, 1, '225'),
                ('neb', 80, 48, '144'), ('verdagpu', 100, 60, '224.76'),
                ('outdisk', 500, 300, '11.60'), ('e2eh', 100, 60, '60648')]:
            self.assertEqual(line(rates[key], before, after)['savings'], D(expected))
        self.assertEqual(rates['outdisk']['currency'], 'EUR')
        self.assertEqual(rates['e2eh']['currency'], 'INR')

    def test_exact_meter_review(self):
        initial = table('pricing-followup.csv', 'address')
        reviewed = table('meter-review.csv', 'address')
        estimates = table('estimates.csv', 'address')
        self.assertEqual(set(reviewed), {a for a, r in initial.items() if not r['rate_id']})
        self.assertEqual(len(reviewed), 416)
        self.assertEqual(sum(bool(r['rate_id']) for r in reviewed.values()), 146)
        self.assertEqual(len({r['rate_id'] for r in reviewed.values() if r['rate_id']}), 84)
        for address, review in reviewed.items():
            with self.subTest(address=address):
                self.assertIn(review['resource'], catalog()[address]['resources'])
                self.assertTrue(review['discovery_query'].strip())
                self.assertGreaterEqual(int(review['results_returned']), 0)
                row = estimates[address]
                self.assertEqual(review['rate_id'], row['rate_id'])
                self.assertEqual(review['basis'], row['basis'])
                if review['rate_id']:
                    self.assertEqual(row['resource'], review['resource'])
                else:
                    self.assertEqual([row[k] for k in ('before', 'after', 'savings')], ['', '', ''])
                if review['basis'] == 'marketplace_software':
                    rate = table('rates.csv', 'id')[review['rate_id']]
                    self.assertIn('aws.amazon.com/marketplace/pp/prodview-', rate['source'])
                    self.assertEqual(rate['unit'], 'software-instance-hour')

    def test_same_suffix_and_missing_evidence(self):
        from .pricing import price_row
        rows = table('estimates.csv', 'address')
        rates = table('rates.csv', 'id')
        self.assertEqual(rows['elastic/ec']['rate_id'], 'security-es')
        self.assertEqual(rows['nitrado/ec']['basis'], 'quote_required')
        # Even a lookalike resource cannot override the address decision.
        self.assertFalse(price_row(rows['nitrado/ec'], {'ec_security_project'}, rates.values())['rate_id'])
        with self.assertRaises(ValueError):
            price_row(rows['elastic/ec'], {'ec_deployment'}, rates.values())
        with self.assertRaises(ValueError):
            price_row(rows['elastic/ec'], {'ec_security_project'}, [])
        wrong = dict(rates['security-es'], families='different')
        with self.assertRaises(ValueError):
            price_row(rows['elastic/ec'], {'ec_security_project'}, [wrong])

    def test_monthly_minima(self):
        rates = table('rates.csv', 'id')
        for key, floor, below, above, saving in [
                ('pine-std', 50, 150, 200, '16'), ('signoz-team', 49, 160, 200, '11'),
                ('up-block', 5, 1, 3, '10'), ('okta-start', 125, 20, 25, '25')]:
            with self.subTest(key=key):
                self.assertEqual(line(rates[key], below, 0)['after'], floor)
                self.assertEqual(line(rates[key], below, 0)['savings'], 0)
                self.assertEqual(line(rates[key], above, below)['savings'], D(saving))
                self.assertEqual(line(rates[key], below, above, 2)['savings'], -D(saving)-2)

    def test_included_units(self):
        rates = table('rates.csv', 'id')
        for key, limit, price in [('apt-iops', 3000, '0.01'), ('boot-egress', 100, '0.01'),
                                  ('bq-db', 1, '6.25'), ('or-trace', 1, '8'), ('ld-connect', 5, '12')]:
            self.assertEqual(line(rates[key], limit, 0)['savings'], 0)
            self.assertEqual(line(rates[key], limit+1, 0)['savings'], D(price))
        self.assertEqual(line(rates['or-trace'], 10, 0)['savings'], 72)
        self.assertEqual(line(rates['bq-db'], 1.5, 0.5)['savings'], D('3.125'))
        for key, value in [('or-trace', 11), ('s3-logs', 50001), ('rack-ha', 1.5),
                           ('apt-iops', 3000.5), ('up-block', 2.5), ('light-lab', 0.1),
                           ('power-premium', 2000), ('okta-start', 1.5)]:
            with self.assertRaises(ValueError):
                line(rates[key], value, 0)

    def test_regional_and_listing_examples(self):
        rows = table('estimates.csv', 'address')
        for address, currency, before, after, expected in [
                ('navercloudplatform/ncloud', 'KRW', 7200, 0, '1152'),
                ('wilac-pv/ks3', 'CNY', 1000, 600, '48'),
                ('magalucloud/mgc', 'BRL', 3600, 0, '0.0479315052'),
                ('bizflycloud/bizflycloud', 'VND', 3, 2, '95000'),
                ('fortinetdev/fortios', 'USD', 240, 120, '122.40'),
                ('webbankir/apisix', 'USD', 240, 120, '2.40'),
                ('stackitcloud/stackit', 'EUR', 480, 240, '23.9028287952')]:
            result = scenario(address, rows[address]['version'], before=before, after=after)
            self.assertEqual(result['currency'], currency)
            self.assertEqual(result['savings'], D(expected))
            self.assertFalse(result['example'])

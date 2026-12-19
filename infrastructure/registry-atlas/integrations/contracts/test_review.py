import unittest,collections,json
import releases,providers,evidence
from jsonschema import Draft202012Validator
class Review(unittest.TestCase):
    def test_review_all_versions(self):
        reasons=collections.Counter()
        for i in range(64):
            for a,r in releases.shard(f'{i:02x}').items():
                if 'recheck' not in r:continue
                review=r['recheck']
                if r['pin']:
                    self.assertTrue(releases.BUILD.fullmatch(r['pin']['version']))
                    self.assertEqual(len(r['pin']['shasum']),64)
                    reasons['build']+=1
                else:
                    self.assertEqual(len(review['kinds']),1)
                    reasons[review['kinds'][0]]+=1
                for host,row in review['registries'].items():
                    self.assertEqual(row['address'],a)
                    for v in row['versions']:
                        info=releases.candidate(a,host,v)
                        if 'requirement' in info:
                            self.assertEqual(info['requirement']['version'],'= '+v)
                            self.assertEqual(info['kind'],'prerelease')
        self.assertEqual(reasons,{'build':14,'prerelease':399,'noncanonical':4})
        with self.assertRaises(ValueError):releases.candidate('a0s/postgresql','registry.terraform.io','1.14.0')
    def test_all_declarations(self):
        index=evidence.index()
        self.assertEqual(len(index['addresses']),4369)
        total=0
        for a in index['addresses']:
            row=evidence.record(a)
            self.assertEqual(row['address'],a)
            self.assertEqual(row['state'],index['states'][a])
            self.assertEqual(row['state']=='archived',a in providers.FILES)
            for group,b in enumerate(row['rows']):
                obj=evidence.inspect(a,group)
                self.assertTrue(obj['source'].startswith('https://'))
                self.assertFalse(obj['provider_export'])
                shape=obj['schema']
                self.assertTrue(shape['x-partial'])
                self.assertTrue(set(shape['required'])<=shape['properties'].keys())
                self.assertEqual(set(b['fields']),set(shape['properties']))
                total+=len(b['fields'])
        self.assertEqual(total,index['counts']['field_occurrences'])
    def test_partial(self):
        a='0011blindmice/argocd'
        schema=evidence.inspect(a,0)['schema']
        Draft202012Validator.check_schema(schema)
        self.assertEqual(schema['properties']['server_addr']['type'],'string')
        for bad in [{'fake':True},{'auth_token':'test'},{'server_addr':123}]:
            with self.assertRaises(ValueError):evidence.check(a,0,bad)
        self.assertTrue(evidence.check(a,0,{'server_addr':'demo.invalid'})['partial'])
        with self.assertRaises(ValueError):evidence.inspect(a,-1)
        self.assertEqual(evidence.search(scope='archived')['total'],111)
if __name__=='__main__':unittest.main()

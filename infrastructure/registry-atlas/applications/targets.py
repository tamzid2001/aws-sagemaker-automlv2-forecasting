"""Attribute product names only with a source observation. Never transplant API operations."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def compact(s):
    return re.sub('[^a-z0-9]','',s.lower())


def vocabulary():
    names={compact(x):x for x in (ROOT/'products.txt').read_text().split()}
    names.update(aws2='AWS',aws3='AWS',awstest='AWS',faws='AWS',awscognito='AWS',aws4490='AWS',
                 awsutils='AWS',googlecustom='Google Cloud',awsconnect='AWS',vaultold='Vault',
                 kubernetesalpha='Kubernetes',opentelekomcloud='Open Telekom Cloud',akp='Akuity',
                 githubenterprise='GitHub Enterprise',staws='AWS',stazuread='Azure AD',
                 kuberneteswait='Kubernetes',githubactions='GitHub Actions',githubapp='GitHub',
                 gitlabcommit='GitLab',sailpointisc='SailPoint',couchbasecapella='Couchbase Capella',
                 googlesiteverification='Google Site Verification',jiraautomation='Jira',
                 awslambda='AWS Lambda',onepassword='1Password',awsapigateway='AWS',
                 kubectl='kubectl',aap='Ansible Automation Platform',googleworkspace='Google Workspace',azuredevops='Azure DevOps',azuread='Azure AD',
                 bitbucketserver='Bitbucket Server',confluentcloud='Confluent Cloud',
                 googletagmanager='Google Tag Manager',bigip='BIG-IP',kafkaconnect='Kafka Connect',
                 hetznerrobot='Hetzner Robot',confluentschemaregistry='Confluent Schema Registry',
                 netappontap='NetApp ONTAP',pihole='Pi-hole',googlebeta='Google Cloud',
                 hcloud='Hetzner Cloud',awscc='AWS Cloud Control',azurerm='Azure',
                 mongodbatlas='MongoDB Atlas',google='Google Cloud',alicloud='Alibaba Cloud',
                 ibm='IBM Cloud',azurecaf='Azure CAF',redshift='Redshift',
                 mssql='SQL Server',k8s='Kubernetes',rancher2='Rancher',fly='Fly.io',
                 msgraph='Microsoft Graph',oci='Oracle Cloud',
                 ovh='OVHcloud',panos='PAN-OS',vcd='Cloud Director',kafka='Kafka')
    return names


def extract():
    """Record only observed name, source digest and line, without redistributing prose."""
    import hashlib
    names=vocabulary()
    observations=[]
    for p in sorted((ROOT/'.cache/readmes').glob('*.json')):
        a=p.stem.replace('@','/')
        repo,sha,txt=json.loads(p.read_text())
        token=compact(a.split('/')[1])
        name=names.get(token)
        if token=='onepassword' and 'onepassword' in txt.lower():
            name='OnePassword'
        if not re.fullmatch(r'[0-9a-f]{40}',sha):
            continue
        observation=dict(retrieved="2026-12-19",address=a,blob=sha,repository='https://github.com/'+repo,
                         excerpt_sha256=hashlib.sha256(txt.encode()).hexdigest())
        observations.append(observation)
        for i,line in enumerate(txt.splitlines(),1):
            clean=re.sub(r'https?://[^\s)]+|<[^>]+>|!\[.*?\]\(.*?\)',' ',line)
            clean=clean.replace('terraform-provider-',' ').replace('terraform_provider_',' ')
            if not name:
                m=re.search(r'(?i)\b(?:terraform|opentofu)\s+provider\s+for\s+[*_\[\x60]*([a-z0-9][a-z0-9.-]{3,40})',clean)
                if not m or compact(m[1])!=token or token in {
                    'example','testing','test','sample','custom','tools','utilities','crypto',
                    'template','local','hello','command','cloud','platform','data','functions',
                    'terraform','opentofu','demo','scaffolding','dummy','mock','file','generic'}:
                    continue
                name=m[1].strip('.')
            match=re.search(r'(?i)(?<![\w])'+r'[ ._-]*'.join(compact(name))+r'(?![\w])',clean)
            if not match or 'example provider' in clean.lower():
                continue
            observation.update(name=name,line=i)
            break
    (ROOT/'readmes.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in observations))


def signals(row):
    """Normalize only explicit resource identifiers and source filenames, keeping the exact witness."""
    prefix=row['address'].split('/')[1].replace('-','_')+'_'
    for value in row.get('exports',[])+row.get('paths',[]):
        label=value.split('/')[-1].split('.')[0]
        label=re.sub(r'^(?:resource_|data_source_|datasource_)','',label)
        if label.startswith(prefix):
            label=label[len(prefix):]
        if len(label)>=3 and label not in {'index','provider','main','config','utils','client','helpers','test','example','resource','data','schema','go','version','readme','generic'}:
            yield label,value


def resolve(rows):
    from build import providers
    direct={}
    anchors={}
    matches={}
    for x in map(json.loads,(ROOT/'readmes.jsonl').read_text().splitlines()):
        a=x['address']
        if rows[a]['repository'].lower()!=x['repository'].lower():
            raise ValueError(a)
        if not x.get('name'):
            continue
        direct[a]=dict(name=x['name'],basis='readme',reference=a,match='L'+str(x['line']))
        key=a.split('/')[1]
        matches[a]=dict(signals(rows[a]))
        if key not in anchors or len(matches[a])>len(matches[anchors[key]]):
            anchors[key]=a
    for a in ['hashicorp/'+k for k in 'archive null time random external cloudinit tfmigrate local tls http template'.split()]:
        r=providers.engine.frontier.inspect_address(a)['registries']['terraform']
        if not r['description']:
            raise ValueError(a)
        direct[a]=dict(name='',basis='utility',reference=a,match='registry-description')
    out=direct.copy()
    for a,row in rows.items():
        anchor=anchors.get(a.split('/')[1])
        if a in out or not anchor:
            continue
        own=dict(signals(row))
        common=sorted(own.keys() & matches[anchor].keys())
        if len(common)<2:
            continue
        out[a]=dict(name=direct[anchor]['name'],basis='related',reference=anchor,
                    match='|'.join(common[:2]))
    return out


if __name__=='__main__':
    extract()

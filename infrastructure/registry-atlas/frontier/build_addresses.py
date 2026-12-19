"""Build an exhaustive offline address ledger from saved registry snapshots.

No arbitrary provider executable is downloaded or launched.
"""
from __future__ import annotations
import argparse,collections,gzip,hashlib,io,json,pathlib,re,urllib.parse,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=pathlib.Path(__file__).resolve().parent/'data'
ADDRESS=re.compile(r'^[a-z0-9_-]+/[a-z0-9_-]+$')
SEMVER=re.compile(r'^(\d+)\.(\d+)\.(\d+)$')
CATEGORIES={
 "cloud-compute-infrastructure":r'(^|[-_])(aws|azurerm|azure|gcp|google|google-beta|oci|openstack|alicloud|tencentcloud|digitalocean|linode|hcloud|vultr|ovh|scaleway|cloudsigma|equinix|vsphere|proxmox|nutanix|yandex|cloudstack|hetzner|civo|runpod|nebius|fly|render|vercel|netlify|baremetal|awscc|libvirt|lambdalabs|hostman|gridscale|ionos|upcloud|exoscale|leaseweb|sakuracloud|cloudstack|xenorchestra|vsphere|vcd|vmware|cloudinit|opennebula|maas|vagrant|lxd|incus|harvester|vultr|vultrcloud|linode|kamatera|cloudscale|scaleway|e2e|brightbox|oracle|outscale|openstack|ovhcloud|oci|cloudfoundry|ucloud)([-_]|$)',
 "containers-platform":r'(^|[-_])(kubernetes|k8s|helm|docker|rancher|argocd|openshift|nomad|podman|kubectl|containerd|kustomize|flux|fluxcd|rke|k3s|knative|keda|kubevirt|kube|kubernetesalpha|kubernetesmanifest|balena|talos|crossplane|capsule|tanzu|karpenter)([-_]|$)',
 "data-database-analytics":r'(^|[-_])(postgresql|mysql|mongodb|redis|snowflake|databricks|bigquery|clickhouse|cockroach|elastic|opensearch|kafka|confluent|pulsar|supabase|neon|pinecone|database|dbt|cassandra|scylla|documentdb|dynamodb|mysqlserver|postgres|mssql|sqlserver|mariadb|timescale|timescaledb|tidb|yugabyte|influxdb|prometheus|redshift|rabbitmq|nats|opensearch|solr|qdrant|weaviate|milvus|minio|trino|starburst|fivetran|airbyte|airflow|dbtcloud|flink|spark|hadoop|snowplow|materialize|redpanda|mongodb-atlas|mongodbatlas)([-_]|$)',
 "network-dns-edge":r'(^|[-_])(dns|cloudflare|route53|akamai|fastly|bunny|dnsimple|powerdns|ns1|infoblox|tailscale|zerotier|twingate|f5|packetfabric|megaport|cisco|fortios|paloalto|network|headscale|pritunl|wireguard|openvpn|strongswan|netbox|unifi|mikrotik|routeros|vyos|pfsense|opnsense|arista|juniper|panos|avi|nsxt|consul|zerotier|twingate|cloudflare|barracuda|zscaler|haproxy|traefik|nginx|envoy|bgp|ipam|akamai|gandi|namecheap|godaddy|porkbun|desec|duckdns|adguard|sambadns)([-_]|$)',
 "identity-security":r'(^|[-_])(vault|okta|auth0|keycloak|azuread|1password|snyk|sonarqube|security|iam|cert|certificates|tls|secrets|crowdstrike|saml|oidc|apono|authentik|boundary|teleport|duo|cyberark|wazuh|tenable|lacework|wiz|sophos|bitwarden|passbolt|keeper|sops|veracode|checkmarx|prisma|trivy|sentinelone|pomerium|zitadel|dex|kanidm)([-_]|$)',
 "observability-incident":r'(^|[-_])(datadog|grafana|prometheus|newrelic|pagerduty|sentry|splunk|dynatrace|monitoring|observability|opsgenie|statuscake|uptimerobot|betteruptime|betterstack|honeycomb|signoz|opentelemetry|otel|victoriametrics|loki|tempo|logdna|logtail|sumologic|coralogix|logicmonitor|zabbix|checkmk|uptime|statuspage|incident|lightstep)([-_]|$)',
 "developer-workflow":r'(^|[-_])(github|gitlab|bitbucket|jenkins|circleci|buildkite|azuredevops|argocd|jira|atlassian|artifactory|nexus|dockerhub|teamcity|spinnaker|gitea|forgejo|drone|tekton|harness|octopus|spacelift|env0|atlantis|scalr|coder|devpod|launchdarkly|split|unleash|sentry|jfrog|harbor|renovate|dependabot)([-_]|$)',
 "ai-model-services":r'(^|[-_])(openai|anthropic|huggingface|bedrock|llm|gemini|ai|inference|mistral|cohere|replicate|together|groq|ollama|huggingface|perplexity|openrouter|deepseek|langchain|langfuse|mlflow|sagemaker|vertexai|runpod)([-_]|$)',
 "terraform-utility":r'(^|[-_])(random|null|local|time|external|template|archive|http|utility|utils|shell|exec|localfile|file|json|yaml|regex|assert|test|mock|dummy|example|hello|helloworld|echo|empty|noop|validation|validator|debug|testing)([-_]|$)',
 "saas-business":r'(^|[-_])(salesforce|slack|servicenow|zendesk|hubspot|stripe|workday|notion|monday|shopify|mailgun|twilio|discord|miro|linear|asana|clickup|trello|zoom|sendgrid|mailchimp|postmark|resend|mattermost|rocketchat|zulip|teams|slack|pagerduty|freshdesk|freshservice|intercom|workos|chargebee|paddle|contentful|sanity|wordpress|strapi|appstore|mailboxorg)([-_]|$)',
}
def read(path):
 return json.load(gzip.open(path,'rt')) if path.suffix=='.gz' else json.loads(path.read_text())
def save(path,obj):
 raw=json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.suffix=='.gz':
  with path.open('wb') as f:
   with gzip.GzipFile(fileobj=f,mode='wb',mtime=0,filename='') as z:z.write(raw)
 else:path.write_bytes(raw)
def bucket(address):return f'{int(hashlib.sha256(address.encode()).hexdigest()[:2],16)%64:02x}'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def newest(versions):
 stable=[(tuple(map(int,SEMVER.fullmatch(v['version']).groups())),v) for v in versions if isinstance(v.get('version'),str) and SEMVER.fullmatch(v['version'])]
 return max(stable,key=lambda x:x[0])[1] if stable else None
def github_repo(url):
 if not isinstance(url,str):return None
 u=urllib.parse.urlsplit(url)
 if u.scheme!='https' or u.hostname!='github.com' or u.username or u.password:return None
 parts=u.path.strip('/').split('/')
 if len(parts)<2 or not all(re.fullmatch(r'[A-Za-z0-9_.-]+',x) for x in parts[:2]):return None
 return ('https://github.com/'+parts[0]+'/'+parts[1].removesuffix('.git')).lower()
def classify(address,known):
 if address in known:return {'category':known[address]['category'],'basis':'exact prior catalog address','confidence':'cataloged address'}
 name=address.split('/')[1];matches=[k for k,pattern in CATEGORIES.items() if re.search(pattern,name,re.I)]
 if len(matches)==1:return {'category':matches[0],'basis':'provider type-name token match','confidence':'heuristic candidate'}
 if matches:return {'category':'ambiguous','basis':'multiple provider type-name matches','candidate_categories':matches,'confidence':'needs review'}
 return {'category':'unclassified','basis':'no unique type-name rule','confidence':'needs review'}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--tofu-archive',type=pathlib.Path,required=True);ap.add_argument('--terraform-pages',type=pathlib.Path,required=True);ap.add_argument('--version-probes',type=pathlib.Path);ap.add_argument('--out',type=pathlib.Path,default=OUT);a=ap.parse_args();dest=a.out;dest.mkdir(parents=True,exist_ok=True)
 tf=read(ROOT/'data/terraform.json.gz');tofu=read(ROOT/'data/opentofu.json.gz');pulumi=read(ROOT/'data/pulumi.json.gz');summary=read(ROOT/'data/summary.json')
 tfmap={r['address'].casefold():r for r in tf};tomap={r['address'].casefold():r for r in tofu};union=sorted(set(tfmap)|set(tomap))
 assert len(union)==summary['registry']['terraform_opentofu']['distinct_casefold_addresses_union']
 # Retain v2 metadata by exact original ID; reject mismatch with published snapshot.
 raw={}
 for page in sorted(a.terraform_pages.glob('*.json')):
  for item in read(page)['data']:raw[str(item['id'])]=item.get('attributes',{})
 known={}
 for dir in ['expanded-tools','next-tools']:
  for r in read(ROOT.parent/dir/'providers.json'):
   known[r['source'].casefold()]={'catalog':dir,'key':r.get('key',r.get('name',r['display_name'])),'category':r.get('category','previous infrastructure catalog'),'version':r['version'],'object_count':sum(r.get(f,0) for f in ('resources','data_sources','ephemeral_resources','functions')),'schema_sha256':r.get('schema_sha256')}
 for addr,k,cat in [('hashicorp/aws','aws','hyperscale cloud'),('hashicorp/google','gcp','hyperscale cloud'),('hashicorp/azurerm','azure','hyperscale cloud'),('oracle/oci','oci','hyperscale cloud'),('snowflakedb/snowflake','snowflake','data platform')]:
  known.setdefault(addr,{'catalog':'original SDK catalog','key':k,'category':cat})
 probe={}
 if a.version_probes and a.version_probes.exists():
  for path in a.version_probes.glob('*.json'):
   r=read(path);probe[r['address'].casefold()]=r
 z=zipfile.ZipFile(a.tofu_archive); prefix=z.namelist()[0].split('/')[0]+'/'
 # Associate explicit Pulumi OpenTofu package source/publisher/name only.
 pu=collections.defaultdict(list)
 for r in pulumi:
  if r['source']=='opentofu':pu[f"{r['publisher']}/{r['name']}".casefold()].append({'source':r['source'],'publisher':r['publisher'],'package':r['name'],'version':r['version'],'schema_url':r.get('schemaURL')})
 ledger=collections.defaultdict(list); groups=collections.defaultdict(list);counts=collections.Counter();categories=collections.Counter();version_total=0;target_total=0;total_size=0
 for addr in union:
  if not ADDRESS.fullmatch(addr):
   o=tomap.get(addr)
   if not o:raise ValueError('unexpected malformed Terraform address')
   blob=z.read(prefix+o['metadata_path']);git=hashlib.sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()
   if git!=o['blob_sha']:raise ValueError(f'OpenTofu Git blob mismatch {addr}')
   malformed=json.loads(blob);version_total+=len(malformed['versions']);target_total+=sum(len(v.get('targets',[])) for v in malformed['versions'])
   ledger[bucket(addr)].append({'address':addr,'status':'quarantined_invalid_address','classification':{'category':'invalid-address','basis':'metadata path has more than two address segments','confidence':'format validation'},'registries':{'opentofu':{'metadata_path':o['metadata_path'],'git_blob_sha':git,'versions_count':len(malformed['versions']),'versions':[v['version'] for v in malformed['versions']]}},'recommended_pin':None,'working_integration_verified':False,'live_deployment_tested':False})
   counts['addresses_processed']+=1;counts['tofu_blob_verified']+=1;counts['quarantined_invalid_address']+=1;categories['invalid-address']+=1
   continue
  counts['valid_address_syntax']+=1
  t=tfmap.get(addr);o=tomap.get(addr);r={'address':addr,'publisher_namespace':addr.split('/')[0],'provider_type':addr.split('/')[1],'classification':classify(addr,known),'status':'registry_metadata_only','registries':{},'catalog_reference':known.get(addr),'pulumi_exact_matches':pu.get(addr,[]),'working_integration_verified':False,'live_deployment_tested':False}
  categories[r['classification']['category']]+=1;counts['addresses_processed']+=1
  if t:
   attr=raw.get(str(t['id']))
   if not attr or str(attr.get('full-name','')).casefold()!=addr:raise ValueError(f'Terraform source ID mismatch {addr}')
   r['registries']['terraform']={'id':t['id'],'original_address':t['address'],'tier':t['tier'],'downloads':t['downloads'],'source_repository':t.get('source'),'repository_id':attr.get('repository-id'),'publisher_display_name':attr.get('owner-name') or None,'description':str(attr.get('description') or '')[:300],'unlisted':t.get('unlisted'),'registry_page':f'https://registry.terraform.io/providers/{addr}/latest/docs','versions_url':f'https://registry.terraform.io/v1/providers/{addr}/versions'}
   counts['terraform_metadata_reconciled']+=1
  if o:
   blob=z.read(prefix+o['metadata_path']);git=hashlib.sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()
   if git!=o['blob_sha']:raise ValueError(f'OpenTofu Git blob mismatch {addr}')
   data=json.loads(blob);versions=data['versions']; version_total+=len(versions);target_total+=sum(len(v.get('targets',[])) for v in versions)
   latest=newest(versions);target=next((x for x in latest.get('targets',[]) if x['os']=='linux' and x['arch']=='amd64'),None) if latest else None
   info={'metadata_path':o['metadata_path'],'git_blob_sha':git,'registry_tree_sha':summary['registry']['opentofu']['tree_sha'],'versions_count':len(versions),'versions':[v['version'] for v in versions],'version_error_count':len(data.get('versions_errors') or []),'warnings_present':bool(data.get('warnings')),'registry_page':f'https://search.opentofu.org/provider/{addr}/latest'}
   if latest:
    info['latest_observed_stable']={'version':latest['version'],'protocols':latest.get('protocols',[]),'platforms':sorted({x['os']+'/'+x['arch'] for x in latest.get('targets',[])}),'linux_amd64':target,'shasums_url':latest.get('shasums_url'),'shasums_signature_url':latest.get('shasums_signature_url')}
    if target:total_size+=target.get('size') or 0
   r['registries']['opentofu']=info;counts['tofu_blob_verified']+=1;counts['tofu_with_stable_release']+=bool(latest);counts['tofu_with_linux_amd64_stable']+=bool(target);counts['tofu_with_version_errors']+=bool(data.get('versions_errors'))
  if addr in probe:
   pv=probe[addr];r['terraform_version_probe']={k:pv[k] for k in ('status','source','response_sha256','http_status','error','warnings') if k in pv}
   if pv.get('status')=='observed':
    vs=pv['versions'];last=newest(vs);r['terraform_version_probe'].update(versions_count=len(vs),versions=[x['version'] for x in vs],latest_observed_stable=last)
    counts['terraform_version_probes_observed']+=1
   counts['terraform_version_probes_attempted']+=1
  # Select source-qualified pin; never substitute a Tofu release for Terraform on no evidence.
  cat=known.get(addr)
  if cat and cat.get('version') and t:
   r['recommended_pin']={'registry':'registry.terraform.io','version':cat['version'],'basis':'previous schema extraction'}
   r['status']='prior_schema_catalog'
   counts['prior_schema_catalog']+=1
  elif o and r['registries']['opentofu'].get('latest_observed_stable'):
   r['recommended_pin']={'registry':'registry.opentofu.org','version':r['registries']['opentofu']['latest_observed_stable']['version'],'basis':'verified OpenTofu metadata, artifact not downloaded'}
   r['status']='release_metadata_ready'
  elif (r.get('terraform_version_probe') or {}).get('latest_observed_stable'):
   r['recommended_pin']={'registry':'registry.terraform.io','version':r['terraform_version_probe']['latest_observed_stable']['version'],'basis':'public registry version response, artifact not downloaded'}
   r['status']='release_metadata_ready'
  else:r['recommended_pin']=None
  counts['address_with_pin']+=bool(r['recommended_pin'])
  # Repository identity is NOT corporate affiliation. Use source URL or observed release URL.
  tfrepo=github_repo(t.get('source')) if t else None;orepo=github_repo(target.get('download_url')) if o and target else None
  ids=r.get('registries',{}).get('terraform',{}).get('repository_id')
  evidence=[x for x in [tfrepo,orepo] if x]; r['repository_evidence']={'terraform_source_repo':tfrepo,'opentofu_linux_artifact_repo':orepo,'terraform_repository_id':ids,'cross_source_conflict':bool(tfrepo and orepo and tfrepo!=orepo)}
  if tfrepo and orepo and tfrepo!=orepo:counts['repository_source_conflicts']+=1
  # Prefer observed repo URL, leave unresolved rather than guessing when no evidence.
  identity=tfrepo or orepo
  if identity:groups[identity].append(addr);r['repository_group']=identity;counts['address_with_repository_group']+=1
  else:r['repository_group']=None
  ledger[bucket(addr)].append(r)
 manifest={}
 for k,records in sorted(ledger.items()):
  path=dest/'addresses'/f'{k}.json.gz';save(path,records);manifest[k]={'file':str(path.relative_to(dest)),'count':len(records),'sha256':sha(path)}
 group_rows=[{'repository':k,'addresses':sorted(v),'count':len(v)} for k,v in sorted(groups.items())]
 save(dest/'repository-groups.json.gz',group_rows)
 counts['repository_groups']=len(groups);counts['multi_address_repository_groups']=sum(len(v)>1 for v in groups.values());counts['distinct_registry_namespaces']=len({x.split('/')[0] for x in union})
 result={'snapshot':summary['snapshot'],'counts':dict(counts),'categories':dict(categories),'open_tofu_version_records':version_total,'open_tofu_platform_target_records':target_total,'latest_stable_linux_amd64_archive_sum_bytes':total_size,'manifest':manifest,'repository_groups_file':{'file':'repository-groups.json.gz','sha256':sha(dest/'repository-groups.json.gz'),'count':len(group_rows)},'caveat':'A repository group or publisher namespace is not a distinct verified company. No new provider plugin executed. Version metadata does not verify artifact or integration.'}
 save(dest/'address-manifest.json',result); print(json.dumps({k:v for k,v in result.items() if k!='manifest'},indent=2))
if __name__=='__main__':main()

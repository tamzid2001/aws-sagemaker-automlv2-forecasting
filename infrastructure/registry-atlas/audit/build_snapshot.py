from __future__ import annotations
import pathlib,json,gzip,collections,hashlib,re,shutil
R=pathlib.Path('research'); A=pathlib.Path('repo/infrastructure/registry-atlas'); D=A/'data'; D.mkdir(exist_ok=True)
def j(p):return json.loads(pathlib.Path(p).read_text())
def save(name,obj):
 f=D/name; f.parent.mkdir(parents=True,exist_ok=True)
 if name.endswith('.gz'):f.write_bytes(gzip.compress(json.dumps(obj,separators=(',',':'),ensure_ascii=False).encode(),compresslevel=9,mtime=0))
 else:f.write_text(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
def hashf(f):return hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()
def index_blob(p,name):
 o=j(p);save(name,o);return name
pages=[j(p) for p in sorted((R/'tfv2').glob('*.json'),key=lambda p:int(p.stem))]
tfdata=[x for p in pages for x in p['data']]; byid={}
for x in tfdata:
 a=x['attributes'];byid[x['id']]={'id':x['id'],'address':a['full-name'],'tier':a['tier'],'source':a.get('source'),'downloads':a.get('downloads'),'unlisted':a.get('unlisted')}
tfrows=sorted(byid.values(),key=lambda x:x['address'].lower());save('terraform.json.gz',tfrows)
tree=j(R/'tofu-tree.json');tofu=[{'address':'/'.join(x['path'].split('/')[2:]).removesuffix('.json'),'metadata_path':x['path'],'blob_sha':x['sha']} for x in tree['tree'] if x['type']=='blob' and x['path'].startswith('providers/') and x['path'].endswith('.json')]
modules=[{'address':'/'.join(x['path'].split('/')[2:]).removesuffix('.json'),'metadata_path':x['path']} for x in tree['tree'] if x['type']=='blob' and x['path'].startswith('modules/') and x['path'].endswith('.json')]
save('opentofu.json.gz',tofu);save('opentofu-modules.json.gz',modules)
pulumi=j(R/'pulumi-complete.json'); save('pulumi.json.gz',[{k:x.get(k) for k in ('source','publisher','name','version','category','repoUrl','schemaURL','visibility')} for x in pulumi])
apis=j(R/'apis-guru.json')
save('apis-guru.json.gz',[{'address':k,'version':v['preferred'],'spec_url':v['versions'][v['preferred']].get('swaggerUrl'),'versions':len(v['versions'])} for k,v in sorted(apis.items())])
fac=j(R/'pdb-all.json')['data'];f=[x for x in fac if x.get('status')=='ok'];country=collections.Counter(x['country'] for x in f);org=collections.Counter((x['org_id'],x['org_name']) for x in f)
# Store aggregates only; no physical locations, street addresses or direct contact details.
save('facility-aggregates.json',{'source':'https://www.peeringdb.com/api/fac?status=ok&fields=id,org_id,org_name,country,status','scope':'Active PeeringDB facility records; a single record can cover multiple buildings, and non-registered facilities are excluded','active_facility_records':len({x['id'] for x in f}),'organizations':len({x['org_id'] for x in f}),'countries_territories':len(country),'by_country':dict(country.most_common()),'top_organizations_by_records':[{'organization':name,'registered_records':n} for (_,name),n in org.most_common(25)],'response_sha256':hashf(R/'pdb-all.json')})
# preserve ordered country's numbers for display despite json sorted keys: API sorts at read time.
cloud={}
for k,b,field,source in [('aws','aws-ip','region','https://ip-ranges.amazonaws.com/ip-ranges.json'),('gcp','gcp-ip','scope','https://www.gstatic.com/ipranges/cloud.json')]:
 d=j(R/(b+'.json'));labels=sorted({x[field] for x in d.get('prefixes',[])+d.get('ipv6_prefixes',[]) if field in x})
 cloud[k]={'source':source,'source_timestamp':d.get('createDate',d.get('creationTime')),'scope_labels':labels,'count_including_global_or_special_labels':len(labels),'scope':'Published network prefix scope labels, not physical data centers or an exhaustive region/zone list,'}
save('public-cloud-scopes.json',cloud)
source_rows={k:(api,[p for p in packages.split(',') if p],prod) for k,api,packages,prod in (x.split('\t') for x in (R/'provider-sources.tsv').read_text().splitlines())}
docobs=j(R/'docs-observations.json')
sdk={}; totalpy=0
for f in sorted((R/'sdk').glob('*.json')):
 if f.name.endswith('.symbols.json'):continue
 d=j(f);pkg=d['package'];d['language']='python'
 sym=f.with_name(pkg+'.symbols.json')
 if sym.exists():d['symbol_index']=index_blob(sym,'sdk/python-'+pkg+'.json.gz')
 cli=R/'cli'/(pkg+'.commands.json')
 if cli.exists():
  d['command_index']=index_blob(cli,'cli/python-'+pkg+'.json.gz');d['static_cli_candidates']=len(j(cli))
 sdk[pkg]=d
npm=collections.defaultdict(list)
for f in sorted((R/'npm').glob('*.json')):
 if f.name.endswith('.exports.json'):continue
 d=j(f);d['language']='javascript/typescript';sym=f.with_suffix('.exports.json')
 if sym.exists():d['symbol_index']=index_blob(sym,'sdk/npm-'+f.stem+'.json.gz')
 candidates=d.pop('cli_candidates',[])
 if candidates:save('cli/npm-'+f.stem+'.json.gz',candidates);d['command_index']='cli/npm-'+f.stem+'.json.gz';d['static_cli_candidates']=len(candidates)
 npm[d['provider']].append(d)
specs=collections.defaultdict(list)
existing={'aiven':'aiven','equinix':'equinix-fabric','mongodb':'mongodb','netlify':'netlify','render':'render','supabase':'supabase','vercel':'vercel'}
for provider,key in existing.items():
 d=j(A.parent/'next-tools/rest'/key/'metadata.json');specs[provider].append({'type':'existing-official','key':key,'source':d['source'],'operations':d['operations'],'sha256':d['sha256']})
methods={'get','put','post','delete','patch','options','head','trace'}
def add_spec(key,f,metadata,typ):
 spec=j(f);rows=[]
 for path,details in sorted(spec['paths'].items()):
  if not isinstance(details,dict):continue
  for method,d in details.items():
   if method not in methods or not isinstance(d,dict):continue
   params=[]
   for x in [*details.get('parameters',[]),*d.get('parameters',[])]:
    if not isinstance(x,dict):continue
    params.append({'name':x.get('name'),'in':x.get('in'),'required':x.get('required'), 'ref':x.get('$ref')})
   rows.append({'method':method.upper(),'path':path,'operation_id':d.get('operationId'),'tags':d.get('tags',[]),'parameters':params,'request_body_declared':'requestBody' in d,'response_codes':list(d.get('responses',{}))})
 label=f'api/{key}-{typ}.json.gz';save(label,rows)
 specs[key].append({'type':typ,'file':label,'source':metadata['source'],'operations':len(rows),'version':spec.get('info',{}).get('version'),'sha256':hashf(f),'scope':'Method/path metadata; reference and body resolution not complete'})
for key,domain in [('openai','openai.com'),('pinecone','pinecone.io')]:
 f=R/(key+'-spec.json')
 if f.exists():add_spec(key,f,{'source':apis[domain]['versions'][apis[domain]['preferred']]['swaggerUrl']},'third-party-historical')
spec_attempts={}
for f in sorted((R/'specs').glob('*.json')):
 if f.name.endswith('.spec.json'):continue
 d=j(f);key=d['provider'];spec_attempts[key]=d
 if d['status']=='machine spec retrieved':add_spec(key,f.with_suffix('.spec.json'),d,'public-vendor-spec')
save('spec-attempts.json',spec_attempts)
pinned=j(A.parent/'next-tools/providers.json')
providers={}
for p in pinned:
 key=p['key']; api,packages,product=source_rows[key]; index=j(A.parent/key/'index.json')
 loc=sorted(x for x in index.get('data',{}) if re.search(r'(?:^|_)(?:data_?centers?|regions?|zones?|locations?|facilit(?:y|ies)|metros?|campuses?|availability_zones?|pops?)(?:$|_)',x,re.I))
 example=j(R/'examples'/(key+'.json'));hcl=j(R/'hcl'/(key+'.json'))
 example['hcl']=hcl
 providers[key]={'name':p['display_name'],'category':p['category'],'api_reference':api,'product_documentation':product,'documentation_http_observation':docobs.get(key,{}),'terraform':{'address':p['source'],'version':p['version'],'schema_sha256':p['schema_sha256'],'registry':p['registry'],'source_repo':p['repo'],'resources':p['resources'],'data_sources':p['data_sources'],'ephemeral':p['ephemeral_resources'],'functions':p['functions'],'families':p['families'],'starter_validated_previous_expansion':p['starter']['validated']},'location_data_sources':loc,'sdk_packages':[sdk[x] for x in packages if x in sdk]+npm[key],'api_indexes':specs[key],'examples':example,'additional_machine_spec_attempt':spec_attempts.get(key),'coverage':{'marketed_products':'documentation root, not item-by-item verified products','undocumented_apis':'not accessible via public documentation; no guessing or probing','live_cloud':'not executed - user selected offline only'}}
save('providers.json',providers)
# Exact counts from observed source records, separate denominators.
def sumfield(rows,k):return sum(x.get(k,0) for x in rows)
ex=[v['examples'] for v in providers.values()];h=[x['hcl'] for x in ex];packages=list(sdk.values());np=[x for r in npm.values() for x in r];apiix=[x for r in specs.values() for x in r]
tfa={x['address'].lower() for x in tfrows};ta={x['address'].lower() for x in tofu}
summary={'snapshot':'2026-12-18 US Eastern','registry':{'terraform':{'source':'https://registry.terraform.io/v2/providers?page[number]=1&page[size]=100','pages_observed':len(pages),'advertised_rows':pages[0]['meta']['pagination']['total-count'],'rows':len(tfdata),'distinct_ids':len(tfrows),'duplicate_rows':len(tfdata)-len(tfrows),'tiers_distinct':dict(collections.Counter(x['tier'] for x in tfrows)),'complete_unique_snapshot':len(tfdata)==len(tfrows)==pages[0]['meta']['pagination']['total-count'],'v1_limitation':'v1 returned offset=100 when offset=200 and subsequent offsets were requested; v2 used instead'},'opentofu':{'source':'https://api.github.com/repos/opentofu/registry/git/trees/main?recursive=1','tree_sha':tree['sha'],'truncated':tree['truncated'],'provider_metadata_files':len(tofu),'module_metadata_files':len(modules)},'pulumi':{'source':'https://api.pulumi.com/api/registry/packages','rows':len(pulumi),'unique_packages':len({(x['source'],x['publisher'],x['name']) for x in pulumi}),'pages':len(list(R.glob('pulumi-[0-9].json'))),'terminal_token_absent':not j(R/'pulumi-3.json').get('continuationToken'),'source_counts':dict(collections.Counter(x['source'] for x in pulumi))},'apis_guru':{'source':'https://api.apis.guru/v2/list.json','catalog_entries':len(apis),'preferred_specs_only':True},'terraform_opentofu':{'distinct_casefold_addresses_union':len(tfa|ta),'overlap':len(tfa&ta),'terraform_only':len(tfa-ta),'opentofu_only':len(ta-tfa)}},'facility':{'records':len({x['id'] for x in fac if x.get('status')=='ok'}),'organizations':len({x['org_id'] for x in fac if x.get('status')=='ok'}),'countries_territories':len(country)},'cloud_scopes':{k:v['count_including_global_or_special_labels'] for k,v in cloud.items()},'providers':{'count':len(providers),'location_data_source_candidates':sum(len(v['location_data_sources']) for v in providers.values()),'providers_with_location_candidates':sum(bool(v['location_data_sources']) for v in providers.values()),'documentation_urls_checked':sum(len(v) for v in docobs.values()),'documentation_http_2xx':sum(v.get('http_observation','').startswith('2') for x in docobs.values() for v in x.values())},'sdk':{'python_candidates':len(packages),'python_archives_scanned':sum(r['status']=='static wheel inspection' for r in packages),'python_symbols':sumfield(packages,'public_symbols'),'python_files_compiled_or_attempted':sumfield(packages,'python_files'),'python_syntax_errors':sumfield(packages,'syntax_errors'),'python_console_scripts':sum(len(p.get('console_scripts',[])) for p in packages),'python_static_command_candidates':sumfield(packages,'static_cli_candidates'),'npm_candidates':len(np),'npm_archives_scanned':sum(r['status']=='static npm archive scan' for r in np),'npm_export_candidates':sumfield(np,'export_candidates'),'npm_bin_packages':sum(bool(x.get('bin')) for x in np),'npm_static_command_candidates':sumfield(np,'static_cli_candidates'),'providers_with_scanned_package':sum(any(x.get('symbol_index') for x in v['sdk_packages']) for v in providers.values())},'api':{'source_specs':len(apiix),'method_path_entries':sumfield(apiix,'operations'),'new_public_vendor_specs':sum(x['type']=='public-vendor-spec' for x in apiix),'new_public_vendor_operations':sum(x['operations'] for x in apiix if x['type']=='public-vendor-spec'),'historical_third_party_specs':sum(x['type']=='third-party-historical' for x in apiix),'historical_third_party_operations':sum(x['operations'] for x in apiix if x['type']=='third-party-historical'),'existing_official_operations':sum(x['operations'] for x in apiix if x['type']=='existing-official')},'upstream_examples':{'indexed_paths':sumfield(ex,'indexed_example_paths'),'retrieved_files':sumfield(ex,'downloaded_example_files'),'provider_archives_scanned':sum(x['status']=='archive scanned' for x in ex),'checks':dict(sum((collections.Counter(x['checks']) for x in ex),collections.Counter())),'hcl_files_submitted_to_fmt':sumfield(h,'hcl_files'),'hcl_files_in_passing_batches':sum(x.get('hcl_files',0) for x in h if x.get('hcl_exit')==0),'hcl_passing_provider_batches':sum(x.get('hcl_exit')==0 for x in h),'hcl_failing_provider_batches':sum(x.get('hcl_exit')==2 for x in h),'hcl_diagnostic_files':sumfield(h,'hcl_diagnostic_files'),'upstream_examples_executed':0,'live_deployments':0}}
save('summary.json',summary)
# Per-provider agent docs reference real pinned schemas and audit outcomes.
for key,v in providers.items():
 t=v['terraform']; e=v['examples']; h=e['hcl']; location=v['location_data_sources']; pkg=v['sdk_packages']
 lines=[f"# {v['name']} — infrastructure API, SDK and CLI evidence","",f"**Category:** {v['category']} · **Pinned Terraform:** [{t['address']} {t['version']}]({t['registry']})","",f"- API reference candidate: {v['api_reference']}","- Product/service documentation root: "+v['product_documentation'],f"- Upstream Terraform source: {t['source_repo']}",f"- Exported Terraform objects: {t['resources']} resources, {t['data_sources']} data sources, {t['ephemeral']} ephemeral resources, {t['functions']} functions; {t['families']} naming families.","- Previous starter template schema validation: "+str(t['starter_validated_previous_expansion']),"", "## Product and API coverage", "The linked documentation is the vendor reference starting point, not a verified enumeration of every marketed SKU. The original provider-specific catalog contains resource/data-source wrappers, exact schemas, family launchers and source metadata. Use those rather than guessing a vendor REST endpoint. Undocumented/private interfaces remain deliberately unimplemented.", "", "## Location and capacity discovery"]
 if location:lines.extend(["Schema-name candidates (inspect parameters and provider docs; not confirmed physical facility lists):",""]+['- `'+x+'`' for x in location])
 else:lines.append("No matching Terraform data-source names in the pinned schema. Read the official documentation for region and location requirements.")
 lines+=["","## SDK and CLI evidence","","| Package | Version | Status | Static symbol/export candidates | CLI entry points |","|---|---|---|---:|---:|"]
 for d in pkg:lines.append(f"| {d['package']} | {d.get('version','unresolved')} | {d['status']} | {d.get('public_symbols',d.get('export_candidates',0))} | {len(d.get('console_scripts',[]))+int(bool(d.get('bin')))} |")
 if not pkg:lines.append("| — | — | No bounded package candidate selected | 0 | 0 |")
 lines+=["","Package names are research candidates, not proof of vendor ownership. Check package project links, license, and the vendor's official SDK page before installing. Symbol candidates include helpers/models and duplicate language builds. Static command declarations are not an executed CLI help tree.","","## REST operation indexes"]
 if v['api_indexes']:lines.extend([f"- {x['type']}: {x['operations']} method/path records, {x['source']}" for x in v['api_indexes']])
 else:lines.append("No complete machine-readable REST operation index was retrieved in this pass. Use the API reference and existing Terraform schemas. Do not infer API names from Terraform.")
 lines+=["","## Offline audit",f"- Source archive: {e['status']}; {e['downloaded_example_files']}/{e['indexed_example_paths']} indexed example paths retrieved.",f"- Terraform HCL: {h.get('hcl_files',0)} files submitted to fmt; batch exit {h.get('hcl_exit','not run')}; diagnostic file paths {h.get('hcl_diagnostic_files',0)}.",f"- Other example checks: `{json.dumps(e['checks'],sort_keys=True)}`.","- Live deployments and upstream example execution: **not run** (offline-only selection).","", "## Coded discovery workflow","", "```sh", f"python infrastructure/registry-atlas/atlas.py provider {key}", f"python infrastructure/registry-atlas/atlas.py locations {key}", f"python infrastructure/registry-atlas/atlas.py sdk {key} list", f"python infrastructure/registry-atlas/atlas.py cli {key} list", f"python infrastructure/registry-atlas/atlas.py api {key} GET", f"python infrastructure/{key}/catalog.py --list"]
 if location:lines.append(f"python infrastructure/{key}/catalog.py --kind data --name {location[0]} --schema")
 lines+=["```","","## MCP and gated deployment","Set `QUANTURA_PROVIDER="+key+"` and start `python infrastructure/registry-atlas/mcp_server.py` with the pinned MCP SDK in a dedicated environment. Use `provider_documentation`, `search_sdk`, `search_cli`, `search_api`, `location_discovery`, `inspect_schema` and `plan_deployment`. These are read-only catalog methods; all live activity requires [separate approval](../LIVE_TESTING.md).","",f"[Original Terraform tooling](../../{key}/README.md) · [Full audit](../data/providers.json) · [Atlas README](../README.md)",""]
 (A/'providers'/(key+'.md')).write_text('\n'.join(lines))
config={'mcpServers':{f'quantura-{x}':{'command':'python','args':['/ABSOLUTE/PATH/TO/REPO/infrastructure/registry-atlas/mcp_server.py'],'env':{'QUANTURA_PROVIDER':x}} for x in providers}}
(A/'mcp-provider-config.example.json').write_text(json.dumps(config,indent=2)+'\n')
print(json.dumps(summary,indent=2))

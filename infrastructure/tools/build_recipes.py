"""Create reviewed declarative isolated starter stacks; never invokes a cloud API."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def var(typ,description,default=None,required=False):
    d={"type":typ,"description":description}
    if not required:d["default"]=default
    return d

def write(provider,source,version,variables,provider_config,resources,outputs,data=None):
    dest=ROOT/provider/"terraform";dest.mkdir(exist_ok=True)
    local_name={"aws":"aws","gcp":"google","azure":"azurerm","oci":"oci","snowflake":"snowflake"}[provider]
    doc={"terraform":{"required_version":">= 1.6, < 2.0","required_providers":{local_name:{"source":source,"version":version}}},
         "variable":variables,"provider":{local_name:provider_config},"resource":resources,
         "output":{k:{"value":v} for k,v in outputs.items()}}
    if data:doc["data"]=data
    (dest/"main.tf.json").write_text(json.dumps(doc,indent=2)+"\n")

name=var("string","Unique lowercase deployment name; choose a fresh sandbox identifier.","quantura-demo")
region=var("string","AWS region.","us-east-1")
tags={"Project":"quantura-infrastructure-demo","Run":"${var.name}"}
write("aws","hashicorp/aws",">= 6.0, < 7.0",{"name":name,"region":region},{"region":"${var.region}","default_tags":{"tags":tags}},{
    "aws_vpc":{"main":{"cidr_block":"10.71.0.0/16","enable_dns_support":True,"enable_dns_hostnames":True}},
    "aws_subnet":{"private":{"vpc_id":"${aws_vpc.main.id}","cidr_block":"10.71.1.0/24","map_public_ip_on_launch":False}},
    "aws_s3_bucket":{"private":{"bucket_prefix":"${var.name}-","force_destroy":False}},
    "aws_s3_bucket_public_access_block":{"private":{"bucket":"${aws_s3_bucket.private.id}","block_public_acls":True,"ignore_public_acls":True,"block_public_policy":True,"restrict_public_buckets":True}},
    "aws_s3_bucket_server_side_encryption_configuration":{"private":{"bucket":"${aws_s3_bucket.private.id}","rule":{"apply_server_side_encryption_by_default":{"sse_algorithm":"AES256"}}}},
    "aws_s3_bucket_versioning":{"private":{"bucket":"${aws_s3_bucket.private.id}","versioning_configuration":{"status":"Enabled"}}},
    "aws_s3_bucket_policy":{"tls":{"bucket":"${aws_s3_bucket.private.id}","policy":"${jsonencode({Version=\"2012-10-17\",Statement=[{Sid=\"DenyInsecureTransport\",Effect=\"Deny\",Principal=\"*\",Action=\"s3:*\",Resource=[aws_s3_bucket.private.arn,\"${aws_s3_bucket.private.arn}/*\"],Condition={Bool={\"aws:SecureTransport\"=\"false\"}}}]})}","depends_on":["aws_s3_bucket_public_access_block.private"]}},
    "aws_dynamodb_table":{"metadata":{"name":"${var.name}-metadata","billing_mode":"PAY_PER_REQUEST","hash_key":"id","attribute":{"name":"id","type":"S"},"point_in_time_recovery":{"enabled":True}}},
    "aws_sqs_queue":{"events":{"name":"${var.name}-events","sqs_managed_sse_enabled":True}},
    "aws_cloudwatch_log_group":{"app":{"name":"/quantura/${var.name}","retention_in_days":7}},
}, {"vpc_id":"${aws_vpc.main.id}","subnet_id":"${aws_subnet.private.id}","bucket":"${aws_s3_bucket.private.id}","queue_url":"${aws_sqs_queue.events.url}","metadata_table":"${aws_dynamodb_table.metadata.name}"})

write("gcp","hashicorp/google",">= 6.0, < 8.0",{"name":name,"project":var("string","Existing approved GCP project ID.",required=True),"region":var("string","GCP region.","us-central1"),"bucket_name":var("string","Globally unique private bucket name.",required=True)},
      {"project":"${var.project}","region":"${var.region}"},{
    "google_compute_network":{"main":{"name":"${var.name}-network","auto_create_subnetworks":False}},
    "google_compute_subnetwork":{"private":{"name":"${var.name}-private","network":"${google_compute_network.main.id}","ip_cidr_range":"10.72.1.0/24","region":"${var.region}","private_ip_google_access":True}},
    "google_storage_bucket":{"private":{"name":"${var.bucket_name}","location":"${var.region}","uniform_bucket_level_access":True,"public_access_prevention":"enforced","force_destroy":False,"versioning":{"enabled":True}}},
    "google_pubsub_topic":{"events":{"name":"${var.name}-events"}},
    "google_bigquery_dataset":{"metadata":{"dataset_id":"${replace(var.name, \"-\", \"_\")}_metadata","location":"${var.region}","delete_contents_on_destroy":False}},
}, {"network":"${google_compute_network.main.id}","bucket":"${google_storage_bucket.private.name}","topic":"${google_pubsub_topic.events.id}","dataset":"${google_bigquery_dataset.metadata.dataset_id}"})

write("azure","hashicorp/azurerm",">= 4.0, < 5.0",{
    "name":name,"subscription_id":var("string","Explicit Azure subscription ID.",required=True),"location":var("string","Azure location.","eastus"),
    "storage_account_name":var("string","Globally unique 3-24 lowercase alphanumeric storage account name.",required=True)},
    {"features":{},"subscription_id":"${var.subscription_id}"},{
    "azurerm_resource_group":{"main":{"name":"${var.name}-rg","location":"${var.location}"}},
    "azurerm_virtual_network":{"main":{"name":"${var.name}-vnet","address_space":["10.73.0.0/16"],"location":"${azurerm_resource_group.main.location}","resource_group_name":"${azurerm_resource_group.main.name}"}},
    "azurerm_subnet":{"private":{"name":"private","resource_group_name":"${azurerm_resource_group.main.name}","virtual_network_name":"${azurerm_virtual_network.main.name}","address_prefixes":["10.73.1.0/24"]}},
    "azurerm_storage_account":{"private":{"name":"${var.storage_account_name}","resource_group_name":"${azurerm_resource_group.main.name}","location":"${azurerm_resource_group.main.location}","account_tier":"Standard","account_replication_type":"LRS","min_tls_version":"TLS1_2","allow_nested_items_to_be_public":False,"public_network_access_enabled":False,"shared_access_key_enabled":False}},
    "azurerm_log_analytics_workspace":{"logs":{"name":"${var.name}-logs","location":"${azurerm_resource_group.main.location}","resource_group_name":"${azurerm_resource_group.main.name}","sku":"PerGB2018","retention_in_days":30}},
}, {"resource_group":"${azurerm_resource_group.main.name}","vnet":"${azurerm_virtual_network.main.id}","storage":"${azurerm_storage_account.private.id}"})

write("oci","oracle/oci",">= 7.0, < 9.0",{"name":name,"compartment_id":var("string","Existing approved OCI compartment OCID.",required=True),"region":var("string","OCI region.","us-ashburn-1")},
    {"region":"${var.region}"},{
    "oci_core_vcn":{"main":{"compartment_id":"${var.compartment_id}","display_name":"${var.name}-vcn","cidr_blocks":["10.74.0.0/16"]}},
    "oci_core_subnet":{"private":{"compartment_id":"${var.compartment_id}","vcn_id":"${oci_core_vcn.main.id}","display_name":"${var.name}-private","cidr_block":"10.74.1.0/24","prohibit_public_ip_on_vnic":True}},
    "oci_objectstorage_bucket":{"private":{"compartment_id":"${var.compartment_id}","namespace":"${data.oci_objectstorage_namespace.current.namespace}","name":"${var.name}-objects","access_type":"NoPublicAccess","storage_tier":"Standard","versioning":"Enabled"}},
}, {"vcn":"${oci_core_vcn.main.id}","subnet":"${oci_core_subnet.private.id}","bucket":"${oci_objectstorage_bucket.private.name}"},
    {"oci_objectstorage_namespace":{"current":{"compartment_id":"${var.compartment_id}"}}})

write("snowflake","snowflakedb/snowflake",">= 2.0, < 3.0",{"name":var("string","Unique uppercase SQL identifier.","QUANTURA_DEMO")},
    {},{
    "snowflake_database":{"metadata":{"name":"${var.name}"}},
    "snowflake_schema":{"metadata":{"database":"${snowflake_database.metadata.name}","name":"AGENT_METADATA"}},
    "snowflake_warehouse":{"compute":{"name":"${var.name}_WH","warehouse_size":"XSMALL","auto_suspend":60,"auto_resume":False,"initially_suspended":True}},
}, {"database":"${snowflake_database.metadata.name}","warehouse":"${snowflake_warehouse.compute.name}"})
print("Five starter stacks rendered; no cloud APIs called.")

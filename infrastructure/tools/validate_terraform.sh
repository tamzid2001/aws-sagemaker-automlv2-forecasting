#!/usr/bin/env bash
# Public-provider schema validation only. Never initializes a remote backend,
# performs a plan, or submits an authenticated cloud API request.
set -euo pipefail
provider="${1:-}"
case "$provider" in aws|gcp|azure|oci|snowflake) ;; *) echo "Usage: $0 aws|gcp|azure|oci|snowflake" >&2; exit 2 ;; esac
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
cp -- "$root/$provider/terraform/main.tf.json" "$work/main.tf.json"
if [[ -f "$root/$provider/terraform/.terraform.lock.hcl" ]]; then
  cp -- "$root/$provider/terraform/.terraform.lock.hcl" "$work/.terraform.lock.hcl"
fi
export TF_IN_AUTOMATION=1 AWS_EC2_METADATA_DISABLED=true
terraform -chdir="$work" init -backend=false -input=false -lockfile=readonly
terraform -chdir="$work" validate

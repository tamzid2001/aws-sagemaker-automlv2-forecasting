---
name: leaseweb-cloud-infrastructure
description: Inspect and generate offline Terraform configuration for Leaseweb provider objects.
---

# Leaseweb provider tooling

Read the [pinned provider docs](https://registry.terraform.io/providers/leaseweb/leaseweb/1.32.1/docs) and [repository operating policy](../AGENTS.md).

1. List exact object types with `python infrastructure/leaseweb/catalog.py --list`; choose supported managed resource or data source.
2. Inspect the schema and required-input example. The normalized catalog is not a substitute for conditional requirements or region/edition restrictions.
3. Use JSON with scoped variables to generate a new isolated Terraform configuration; never place credentials in input files or Git.
4. Validate only before reviewing the actual account/project, permission scope, named resources, costs, and plan. Do not automatically apply, use privileged identities, import existing resources, enable services or force deletion.
5. Export results and require separately approved exact destroy plan against the isolated state before removing any owned resources.

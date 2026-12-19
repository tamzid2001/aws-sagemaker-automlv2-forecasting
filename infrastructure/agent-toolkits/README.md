# Official agent toolkits

These instructions use the upstream repositories, not copied or rewritten
proprietary toolkits. Inspect repository licenses and review any skill/scripts
before executing. Use a restricted developer identity, and do not share access
keys in conversation or skill files.

## AWS

Connect the **AWS Core** app in ChatGPT's plugin directory for AWS documentation and
skills; AWS Data Analytics is a separate app. Tool access depends on authorization
and the app's supported capability. It does not imply that existing administrative
credentials in Colab or GitHub are transferred to the app.

For a local Codex terminal:

```bash
codex plugin marketplace add aws/agent-toolkit-for-aws
# Start Codex, open /plugins, install aws-core.
# Alternatively, with AWS CLI >= 2.35.0:
aws configure agent-toolkit
```

- Official toolkit: https://aws.amazon.com/products/developer-tools/agent-toolkit-for-aws/
- Setup: https://docs.aws.amazon.com/agent-toolkit/latest/userguide/quick-start.html
- Upstream: https://github.com/aws/agent-toolkit-for-aws
- IAM: https://docs.aws.amazon.com/agent-toolkit/latest/userguide/security_iam_service-with-iam.html

AWS MCP may use SigV4 through its supported proxy or OAuth per the official
documentation. Documentation-only mode does not require cloud account credentials.
Never configure an administrator key as a default unattended agent identity.

## Google Cloud

```bash
codex plugin marketplace add google/skills
codex plugin add google-cloud-developer@google-plugins
# Only if explicitly authorized, enable developerknowledge.googleapis.com in
# the selected project, create a restricted API key and set it via the environment.
```

Codex project or user configuration, after securing the Developer Knowledge API key:

```toml
[mcp_servers.developer-knowledge]
url = "https://developerknowledge.googleapis.com/mcp"
env_http_headers = { "X-Goog-Api-Key" = "DEVELOPERKNOWLEDGE_API_KEY" }
```

- Upstream: https://github.com/google/skills
- Developer plugin launch and prerequisites: https://cloud.google.com/blog/topics/developers-practitioners/introducing-the-google-cloud-developer-plugin-for-ai-coding-agents
- Agent eval: https://docs.cloud.google.com/gemini/platform/optimize/evaluation/agent-evaluation

Install the evaluation skill individually if desired:

```bash
npx skills add https://github.com/google/agents-cli --skill google-agents-cli-eval
npx skills add https://github.com/google/skills --skill agent-platform-eval-flywheel
```

## Azure

Azure MCP uses Entra ID and Azure RBAC. Connect only in an approved developer
environment. Get the appropriate client integration, then Azure Skills via its
official installation process; the MCP server alone is not the skills bundle.

- https://learn.microsoft.com/en-us/azure/developer/azure-mcp-server/overview
- https://github.com/microsoft/mcp
- https://learn.microsoft.com/azure/azure-resource-manager/management/azure-services-resource-providers

## OCI

Use the official OCI Python SDK and Terraform provider with a dedicated scoped
OCI identity. Do not assume that an AWS credential can authenticate to OCI.

- https://docs.oracle.com/en-us/iaas/tools/python/latest/
- https://docs.oracle.com/en-us/iaas/Content/dev/terraform/home.htm
- https://github.com/oracle/oci-python-sdk
- https://github.com/oracle/terraform-provider-oci

For agent integrations, consult Oracle's current official AI/agent guides and
use OCI IAM policies; no speculative marketplace installation is prescribed.

## Snowflake

Use a scoped Snowflake role for Snowflake-managed MCP and Cortex tools. Review
tool-level grants and SQL access before exposing them. Managed MCP is an account
object and requires account-specific configuration, not a local plugin copied
from an arbitrary repository.

- https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-mcp
- https://docs.snowflake.com/en/developer-guide/snowflake-python-api/reference/latest/index
- https://github.com/snowflakedb/terraform-provider-snowflake

## Security rules

Read-only documentation, SDK metadata and catalog discovery first. Require
explicit user approval for infrastructure creation, data upload, permission
changes, external transfers, paid API calls and destruction. Never run commands
from a downloaded skill without reviewing the source, pinning the revision and
understanding its effect. Use short-lived credentials and documented logs
rather than administrative keys. No cloud account secrets are present in this
repository's infrastructure code.

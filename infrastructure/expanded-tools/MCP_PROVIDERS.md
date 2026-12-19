# Additional cloud provider agent tooling

Research snapshot: 2026-12-18. Consult each official source before enabling a connector. These instructions index and describe the tools; no account was connected or plugin automatically installed. MCP tools can expose private account values, and mutation-capable endpoints may create billable resources. Connect with scoped OAuth, restrict tools to read-only by default, and require a separate plan approval for writes.

| Provider | Official tool / reference | Integration |
| --- | --- | --- |
| Alibaba | [Agent Toolkit](https://github.com/aliyun/alibabacloud-agent-toolkit), [Skills Portal](https://www.alibabacloud.com/help/en/skillsportal/learn-about-the-alibaba-cloud-agent-skills-portal) | See upstream plugin setup; includes SDK guidance and infrastructure planning. |
| Tencent | [CloudBase AI Toolkit](https://github.com/TencentCloudBase/CloudBase-AI-Toolkit), [skills](https://github.com/TencentCloudBase/skills) | CloudBase focused skills and MCP; not a full Tencent Cloud account API. |
| Huawei | [Huawei Cloud Skills](https://github.com/huaweicloud/huaweicloud-skills) | Install selected skills per upstream README. |
| IBM | [IBM MCP collection](https://github.com/IBM/mcp) | Mixed production and experimental servers; select narrowly scoped project. |
| Akamai | [Akamai MCP](https://techdocs.akamai.com/mcp-server/docs/welcome), [setup](https://techdocs.akamai.com/mcp-server/docs/configure-the-mcp-server-endpoint) | Limited availability. Use account-specific gateway and token; no universal endpoint guessed. |
| Databricks | [Official AI Tools](https://github.com/databricks/databricks-agent-skills), [agent skills](https://docs.databricks.com/aws/en/agent-skills), [MCP](https://docs.databricks.com/aws/en/generative-ai/mcp/custom-mcp-usage) | `databricks aitools install`; workspace-specific managed MCP endpoints. |
| CoreWeave | [Public documentation MCP](https://docs.coreweave.com/get-started) | `https://docs.coreweave.com/mcp` (documentation, not live infrastructure). |
| Cloudflare | [Skills](https://github.com/cloudflare/skills), [official MCP](https://developers.cloudflare.com/agents/model-context-protocol/cloudflare/servers-for-cloudflare/) | `https://mcp.cloudflare.com/mcp`, OAuth; mutation possible subject to scopes. |
| DigitalOcean | [Hosted service MCP servers](https://github.com/digitalocean-labs/mcp-digitalocean) | Separate OAuth endpoints for services. |
| OVHcloud | [Official MCP](https://www.ovhcloud.com/en/public-cloud/mcp-server/) | EU, US, CA endpoints. OAuth IAM, permission scope required. |
| Vultr | [MCP preview](https://docs.vultr.com/reference/mcp-server/overview), [source](https://github.com/vultr/vultr-mcp) | `https://mcp.vultr.com/mcp`, read-only public preview. |
| Baidu, Hetzner, Scaleway, NAVER | Each provider's SDK/API/CLI references are in its README | No official universal MCP connection was verified for these four. The repository's own provider SKILL.md and offline Terraform tooling remain usable. |

Cloudflare Codex setup (official repository):

```bash
codex plugin marketplace add cloudflare/skills
codex plugin add cloudflare@cloudflare
```

Databricks setup:

```bash
databricks aitools install
```

Configuration example for MCP clients supporting a top-level `mcpServers` map (verify client format first; *no credentials*):

```json
{
  "mcpServers": {
    "coreweave-docs": {"url": "https://docs.coreweave.com/mcp"},
    "vultr": {"url": "https://mcp.vultr.com/mcp"},
    "cloudflare": {"url": "https://mcp.cloudflare.com/mcp"},
    "ovhcloud-us": {"url": "https://mcp.us.ovhcloud.com/mcp"},
    "digitalocean-apps": {"url": "https://apps.mcp.digitalocean.com/mcp"},
    "digitalocean-databases": {"url": "https://databases.mcp.digitalocean.com/mcp"}
  }
}
```

These are reference configurations only; do not connect all endpoints with admin credentials. [Upstream skill index](UPSTREAM_SKILLS.md) records real read manifests and pinned revisions.

# Official agent tools for selected new platforms

Reference-only, December 18, 2026. No plugins, cloud identities, MCP sessions, or account-wide permissions are configured by this repository. Use vendor-supported OAuth, least privilege, per-user scoping, and explicit approval for writes. Some endpoints can deploy paid resources; do not expose admin keys or make them silent agent tools.

| Provider | Official skills / MCP |
| --- | --- |
| Vercel | [Vercel agent skills](https://github.com/vercel-labs/agent-skills), [hosted Vercel MCP](https://vercel.com/docs/agent-resources/vercel-mcp) at `https://mcp.vercel.com`. |
| Supabase | [Official agent skills](https://github.com/supabase/agent-skills) and [Supabase AI skills guide](https://github.com/supabase/supabase/blob/master/apps/docs/content/guides/ai-tools/ai-skills.mdx). |
| Neon (Databricks platform) | [Neon agent skills](https://github.com/neondatabase/agent-skills), [agent skill setup](https://github.com/neondatabase/website/blob/main/content/docs/ai/agent-skills.md). |
| MongoDB Atlas | [MongoDB agent skills](https://github.com/mongodb/agent-skills), [Atlas MCP plugin](https://github.com/mcp/mongodb-js/mongodb-mcp-server). |
| Datadog | [Datadog Agent Skills](https://github.com/datadog-labs/agent-skills). |
| Runpod | [Official Runpod plugins](https://github.com/runpod/runpod-plugins-official) and [Runpod agent setup](https://agents.runpod.io/). Includes hosted MCP, GPU pods/serverless skills. |
| Netlify | [Official Netlify MCP](https://github.com/netlify/netlify-mcp), which can create and deploy projects. |

Other provider folders have a repository-specific SKILL.md and a verified provider documentation link; absence from this table is **not** a claim that no official MCP server exists.

## Example skills installation (user-initiated)

```bash
npx skills add vercel-labs/agent-skills
npx skills add supabase/agent-skills --skill supabase
npx skills add neondatabase/agent-skills -s neon -s neon-postgres
```

For Runpod, MongoDB and Datadog use the exact client installation commands in the official repositories above. Review the source for the chosen client/version before installing. [Upstream skills manifest inventory](UPSTREAM_SKILLS.md) includes content hashes and archived snapshot digests.

Vercel hosted MCP reference-only client config:

```json
{"mcpServers":{"vercel":{"url":"https://mcp.vercel.com"}}}
```

Do not embed tokens. Before a real connection, explicitly choose the organization/account and restrict mutations to independently approved narrowly scoped requests.

# Integration workspace validation
December 19, 2026. **9 new integration tests passed**, including actual local MCP stdio initialize/list/call. The suite loads and compiles every generated provider adapter, invokes its discovery and initialization functions, confirms exact snapshot membership and manifest identity, checks all workspace ZIP hashes and all generated JSON examples, and verifies that unresolved provider addresses block initialization. All 371 Pulumi package adapters were compiled and called against the retained schema index; all resource/function/type counts were reconciled. The test covers a real retrieved HashiCorp Random documentation example, previously exported RunPod data-source schema, a separately labeled synthetic imported-schema fixture, actual Pulumi Random resource schema and invalid inputs. The extraction test verifies that a materialized workspace contains code/docs and refuses overwriting a destination. Hash mismatch, invalid address and pagination bounds fail closed.

The existing 8 Atlas and 8 Frontier tests also pass. All validation is offline except public metadata retrieval. No new provider package was installed or executed, no upstream examples were executed against live environments, and no authenticated cloud calls or billable resources occurred. The exact input validation supported by the generators is narrower than a provider runtime schema/semantic validation. Do not use these tests as a production-readiness claim.
 
```bash
python -m unittest discover -s infrastructure/registry-atlas/integrations/tests -v
python -m unittest discover -s infrastructure/registry-atlas/frontier/tests -v
python -m unittest discover -s infrastructure/registry-atlas/tests -v
```
Install the pinned Atlas MCP SDK first so stdio tests exercise the actual protocol; without it they explicitly skip.

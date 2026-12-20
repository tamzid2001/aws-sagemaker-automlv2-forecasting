# Vultr

Related address `vultr/vultr`. This link does not establish provider support for individual operations.

Call `app_search` with `{"app":"vultr"}`. Use the returned ID in `app_inspect`.

## Snapshot counts

- rest — 613

## Offline examples

- `app_inspect` (613 mappings) for `DELETE /apikeys/{apikey-id}` with `{"app":"vultr","operation":"vultr-1c6368d7c2745355dd48"}`
- `app_draft` (558 mappings) for `DELETE /bare-metals/{baremetal-id}` with `{"app":"vultr","body":null,"operation":"vultr-ac022ac0bf408e29d2f0","parameters":{"path:baremetal-id":"example"}}`
- `app_check` (558 mappings) for `DELETE /bare-metals/{baremetal-id}` with `{"app":"vultr","body":null,"operation":"vultr-ac022ac0bf408e29d2f0","parameters":{"path:baremetal-id":"example"}}`
- `app_response` (435 mappings) for `GET /account` with `{"app":"vultr","fixture":{"payload":{},"status":"200"},"operation":"vultr-ee6923a6ac423b78322c"}`

## Sources

- [vultr](https://raw.githubusercontent.com/vultr/vultr-mcp/1eabb875112f0d5f921aade9add2dcd6921dbdbd/openapi.json)

See [limitations](../GAPS.md) before using these results.

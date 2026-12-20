# DigitalOcean

Related address `digitalocean/digitalocean`. This link does not establish provider support for individual operations.

Call `app_search` with `{"app":"digitalocean"}`. Use the returned ID in `app_inspect`.

## Snapshot counts

- rest — 1014

## Offline examples

- `app_inspect` (1014 mappings) for `DELETE /v2/account/keys/{ssh_key_identifier}` with `{"app":"digitalocean","operation":"digitalocean-550f8413d1245b0c3983"}`
- `app_draft` (805 mappings) for `DELETE /v2/account/keys/{ssh_key_identifier}` with `{"app":"digitalocean","body":null,"operation":"digitalocean-550f8413d1245b0c3983","parameters":{"path:ssh_key_identifier":"example"}}`
- `app_check` (805 mappings) for `DELETE /v2/account/keys/{ssh_key_identifier}` with `{"app":"digitalocean","body":null,"operation":"digitalocean-550f8413d1245b0c3983","parameters":{"path:ssh_key_identifier":"example"}}`
- `app_response` (617 mappings) for `DELETE /v2/action-gateway/connections/{id}` with `{"app":"digitalocean","fixture":{"payload":{},"status":"200"},"operation":"digitalocean-577a8ee8fe43e8a123bf"}`

## Sources

- [digitalocean](https://raw.githubusercontent.com/digitalocean/openapi/7ced03f28e4b50a9787109754926f8d62f6ae9d7/specification/DigitalOcean-public.v2.yaml)

See [limitations](../GAPS.md) before using these results.

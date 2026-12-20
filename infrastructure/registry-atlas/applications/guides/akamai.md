# Linode API

Related address `linode/linode`. This link does not establish provider support for individual operations.

Call `app_search` with `{"app":"akamai"}`. Use the returned ID in `app_inspect`.

## Snapshot counts

- rest — 556

## Offline examples

- `app_inspect` (556 mappings) for `DELETE /{apiVersion}/account/entity-transfers/{token}` with `{"app":"akamai","operation":"akamai-0bdfe32722e59940786f"}`
- `app_response` (482 mappings) for `DELETE /{apiVersion}/account/entity-transfers/{token}` with `{"app":"akamai","fixture":{"payload":{},"status":"200"},"operation":"akamai-0bdfe32722e59940786f"}`
- `app_draft` (466 mappings) for `DELETE /{apiVersion}/account/oauth-clients/{clientId}` with `{"app":"akamai","body":null,"operation":"akamai-eca2ae007ff5fc2c7bbb","parameters":{"path:apiVersion":"v4","path:clientId":"example"}}`
- `app_check` (466 mappings) for `DELETE /{apiVersion}/account/oauth-clients/{clientId}` with `{"app":"akamai","body":null,"operation":"akamai-eca2ae007ff5fc2c7bbb","parameters":{"path:apiVersion":"v4","path:clientId":"example"}}`

## Sources

- [akamai](https://raw.githubusercontent.com/linode/linode-api-openapi/b3f41f52cbaefa59d7b0140373b08d3a1de1a323/openapi.json)

See [limitations](../GAPS.md) before using these results.

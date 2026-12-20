# Netlify

Related address `netlify/netlify`. This link does not establish provider support for individual operations.

Call `app_search` with `{"app":"netlify"}`. Use the returned ID in `app_inspect`.

## Snapshot counts

- rest — 190

## Offline examples

- `app_inspect` (190 mappings) for `DELETE /accounts/{account_id}` with `{"app":"netlify","operation":"netlify-c120d081103e214456f6"}`
- `app_draft` (179 mappings) for `DELETE /accounts/{account_id}` with `{"app":"netlify","body":null,"operation":"netlify-c120d081103e214456f6","parameters":{"path:account_id":"example"}}`
- `app_check` (179 mappings) for `DELETE /accounts/{account_id}` with `{"app":"netlify","body":null,"operation":"netlify-c120d081103e214456f6","parameters":{"path:account_id":"example"}}`
- `app_response` (142 mappings) for `GET /accounts` with `{"app":"netlify","fixture":{"payload":[],"status":"200"},"operation":"netlify-409a9f3db1afe8707be0"}`

## Sources

- [netlify](https://raw.githubusercontent.com/netlify/open-api/master/swagger.yml)

See [limitations](../GAPS.md) before using these results.

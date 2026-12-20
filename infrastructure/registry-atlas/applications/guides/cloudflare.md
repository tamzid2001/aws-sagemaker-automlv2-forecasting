# Cloudflare

Related address `cloudflare/cloudflare`. This link does not establish provider support for individual operations.

Call `app_search` with `{"app":"cloudflare"}`. Use the returned ID in `app_inspect`.

## Snapshot counts

- rest — 4159
- python — 182
- php — 12

## Offline examples

- `app_inspect` (4353 mappings) for `DELETE /accounts/{account_id}` with `{"app":"cloudflare","operation":"cloudflare-96cb57d941a34fb28c0d"}`
- `app_draft` (3058 mappings) for `DELETE /accounts/{account_id}` with `{"app":"cloudflare","body":null,"operation":"cloudflare-96cb57d941a34fb28c0d","parameters":{"path:account_id":"example"}}`
- `app_check` (3058 mappings) for `DELETE /accounts/{account_id}` with `{"app":"cloudflare","body":null,"operation":"cloudflare-96cb57d941a34fb28c0d","parameters":{"path:account_id":"example"}}`
- `app_response` (175 mappings) for `DELETE /accounts/{account_id}/cloudforce-one/events/dataset/-/groups/{group_id}` with `{"app":"cloudflare","fixture":{"payload":{},"status":"200"},"operation":"cloudflare-fa9f45a8b5cafa7142c4"}`

## Sources

- [921896d9fcf8](https://github.com/cloudflare/cloudflare-python/blob/528eb8e8d494640dceac0db648bb23a0407808fc/src/cloudflare/resources/images/v1/v1.py)
- [be7e2c84aba1](https://github.com/cloudflare/cloudflare-php/blob/e571eedcb7bb6fde417fdc1439dd78338c59e231/src/Endpoints/Zones.php)
- [c8e66138a7a1](https://github.com/cloudflare/cloudflare-python/blob/528eb8e8d494640dceac0db648bb23a0407808fc/src/cloudflare/resources/accounts/accounts.py)
- [cloudflare](https://raw.githubusercontent.com/cloudflare/api-schemas/6a738a000723ebf34ad1da187c84edbf0d71cfd2/openapi.json)
- [de9f9123938b](https://github.com/cloudflare/cloudflare-python/blob/528eb8e8d494640dceac0db648bb23a0407808fc/src/cloudflare/resources/zones/zones.py)
- [f3dd2d757018](https://github.com/cloudflare/cloudflare-python/blob/528eb8e8d494640dceac0db648bb23a0407808fc/src/cloudflare/resources/dns/records.py)

See [limitations](../GAPS.md) before using these results.

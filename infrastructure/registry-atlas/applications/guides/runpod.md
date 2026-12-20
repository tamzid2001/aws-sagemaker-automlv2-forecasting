# Runpod

Related address `runpod/runpod`. This link does not establish provider support for individual operations.

Call `app_search` with `{"app":"runpod"}`. Use the returned ID in `app_inspect`.

## Snapshot counts

- rest — 37
- python — 29

## Offline examples

- `app_inspect` (66 mappings) for `DELETE /containerregistryauth/{containerRegistryAuthId}` with `{"app":"runpod","operation":"runpod-44ab5e3a9ec527e0e669"}`
- `app_draft` (33 mappings) for `DELETE /containerregistryauth/{containerRegistryAuthId}` with `{"app":"runpod","body":null,"operation":"runpod-44ab5e3a9ec527e0e669","parameters":{"path:containerRegistryAuthId":"example"}}`
- `app_check` (33 mappings) for `DELETE /containerregistryauth/{containerRegistryAuthId}` with `{"app":"runpod","body":null,"operation":"runpod-44ab5e3a9ec527e0e669","parameters":{"path:containerRegistryAuthId":"example"}}`
- `app_response` (27 mappings) for `GET /billing/endpoints` with `{"app":"runpod","fixture":{"payload":[],"status":"200"},"operation":"runpod-ea5954044a0ef07cd91c"}`

## Sources

- [0cf0d9c5e421](https://github.com/runpod/runpod-python/blob/722198f2527500a7b9f379e18ab5d6b7edd7fe7b/runpod/endpoint/runner.py)
- [72dc85859aea](https://github.com/runpod/runpod-python/blob/722198f2527500a7b9f379e18ab5d6b7edd7fe7b/runpod/api/graphql.py)
- [af37db04dcaa](https://github.com/runpod/runpod-python/blob/722198f2527500a7b9f379e18ab5d6b7edd7fe7b/runpod/api/ctl_commands.py)
- [runpod](https://raw.githubusercontent.com/runpod/docs/main/api-reference/openapi.json)

See [limitations](../GAPS.md) before using these results.

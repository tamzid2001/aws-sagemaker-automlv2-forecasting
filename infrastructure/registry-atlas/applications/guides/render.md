# Render

Related address `render-oss/render`. This link does not establish provider support for individual operations.

Call `app_search` with `{"app":"render"}`. Use the returned ID in `app_inspect`.

## Snapshot counts

- rest — 279

## Offline examples

- `app_inspect` (279 mappings) for `DELETE /blueprints/{blueprintId}` with `{"app":"render","operation":"render-1d8f9ba3789bc27a8481"}`
- `app_draft` (226 mappings) for `DELETE /blueprints/{blueprintId}` with `{"app":"render","body":null,"operation":"render-1d8f9ba3789bc27a8481","parameters":{"path:blueprintId":"example"}}`
- `app_check` (226 mappings) for `DELETE /blueprints/{blueprintId}` with `{"app":"render","body":null,"operation":"render-1d8f9ba3789bc27a8481","parameters":{"path:blueprintId":"example"}}`
- `app_response` (92 mappings) for `GET /blueprints` with `{"app":"render","fixture":{"payload":[],"status":"200"},"operation":"render-671d727f7899b819958b"}`

## Sources

- [render](https://api-docs.render.com/openapi/render-public-api-1.json)

See [limitations](../GAPS.md) before using these results.

# Supabase Management API

Related address `supabase/supabase`. This link does not establish provider support for individual operations.

Call `app_search` with `{"app":"supabase"}`. Use the returned ID in `app_inspect`.

## Snapshot counts

- rest — 176

## Offline examples

- `app_inspect` (176 mappings) for `DELETE /v1/branches/{branch_id_or_ref}` with `{"app":"supabase","operation":"supabase-8984d329753e9e696908"}`
- `app_draft` (19 mappings) for `DELETE /v1/branches/{branch_id_or_ref}` with `{"app":"supabase","body":null,"operation":"supabase-8984d329753e9e696908","parameters":{"path:branch_id_or_ref":"example"}}`
- `app_check` (19 mappings) for `DELETE /v1/branches/{branch_id_or_ref}` with `{"app":"supabase","body":null,"operation":"supabase-8984d329753e9e696908","parameters":{"path:branch_id_or_ref":"example"}}`
- `app_response` (24 mappings) for `GET /v1/organizations` with `{"app":"supabase","fixture":{"payload":[],"status":"200"},"operation":"supabase-8b84bc49e9211c66087f"}`

## Sources

- [supabase](https://api.supabase.com/api/v1-json)

See [limitations](../GAPS.md) before using these results.

# GitHub GraphQL API

Related address `integrations/github`. This link does not establish provider support for individual operations.

Call `app_search` with `{"app":"github"}`. Use the returned ID in `app_inspect`.

## Snapshot counts

- graphql — 317
- php — 15
- java — 22
- csharp — 3
- rust — 36
- javascript — 13

## Offline examples

- `app_inspect` (406 mappings) for `Query._entities` with `{"app":"github","operation":"github-804b78092a8df7a3c4ea"}`

## Sources

- [275466a71b4d](https://github.com/octokit/octokit.net/blob/7fa5b0fe4a18c9b981b21290c3ca9320b2d6415b/Octokit/Clients/UsersClient.cs)
- [425c2b1d3d45](https://github.com/github-tools/github/blob/540813873309d1889aa50e0708f10baf90b08890/lib/User.js)
- [50f341397d01](https://github.com/octokit/graphql-schema/blob/35101cbbe5e9d8aaf38d8436a0d2db11c8e93c9e/schema.graphql)
- [5b5795c9aa35](https://github.com/hub4j/github-api/blob/1e029e3946a4cae0af347355b0c097dd732490ea/src/main/java/org/kohsuke/github/GHUser.java)
- [9ed2952b333d](https://github.com/XAMPPRocky/octocrab/blob/024c9930527b4f881c9056aacf2c580f52cba6c3/src/api/users.rs)
- [c4543dc487e5](https://github.com/KnpLabs/php-github-api/blob/8522824fbef18f18de419f600060923a3f4edcf1/lib/Github/Api/User.php)

See [limitations](../GAPS.md) before using these results.

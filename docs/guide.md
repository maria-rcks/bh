# Using bh

Build the static Linux executable with `./build.sh linux bh`. Run `./bh --version --built-with` to see the linked TLS library. `--version` reports the GitHub CLI compatibility target and identifies bh. Neither command looks up another executable.

Use `-R OWNER/REPO` on repository commands or set `GH_REPO`. Otherwise bh tries to identify the repository from a local checkout. For API paths, use explicit owner and repository names.

## Commands

| Group | Supported operations |
|---|---|
| `api` | REST GET, HEAD, POST, PUT, PATCH and DELETE. GraphQL queries and mutations. JSON fields, request bodies, selected headers, filtering and GET pagination |
| `auth`, `config` | Check the active login with `auth status`. Read settings with `config get` and `config list` |
| `pr` | list, view, status, diff, checks, create, comment, edit, close, reopen, ready, review, merge |
| `issue` | list, view, create, comment, edit, close, reopen, lock, unlock |
| `label` | list, create, edit, delete |
| `run` | list, view, logs through `view --log` or `--log-failed`, rerun, cancel, delete |
| `workflow` | list, view, run, enable, disable |
| `release` | list, view, create, edit, delete, delete-asset |
| `repo` | list, view, create, edit, rename, archive, unarchive, delete, fork on GitHub |
| `search` | issues, prs |

Only a subset of flags and JSON fields is supported. Use a number or URL for pull request writes. Merging requires an explicit method. Repository creation requires explicit visibility. Deletion commands require confirmation with `--yes`.

## Filtering pull requests

List open, non-draft pull requests from a GitHub App and print their numbers and titles.

```sh
bh pr list -R cli/cli --app dependabot --draft=false --limit 50 --json number,title --jq '.[] | [.number, .title] | @tsv'
```

Use `--draft` for drafts, `--draft=false` for non-drafts, or omit the flag for both. Give `--app` the app slug without the `app/` prefix. Choose either `--app` or `--author`. These filters require GitHub advanced issue search, which returns at most 1,000 matches per query. Narrow the search for larger result sets.

The default limit is 30. An empty list prints `[]` with `--json` and `0` with `--jq length`. Unsupported options such as `--template` fail locally.

## Searching closed issues and merged pull requests

Both list commands accept quoted phrases and labels alongside state qualifiers. For example, to find merged pull requests with a multiword label, run

```sh
bh pr list -R cli/cli --search 'is:merged label:"good first issue"' --json number,title
```

bh sends the original search text to GitHub. A separate `is:closed` or `is:merged` word removes the default open filter. The same text inside a label such as `label:"is:closed"` leaves the default in place.

## Reading check results

`bh pr checks 7 --required` and `--required=true` show only required checks. Use `--required=false` to include optional checks. The last setting wins.

In table output, a failure sets exit code 1. Pending checks set exit code 8 if none failed. A cancelled check displays as `fail` but does not change the exit code. For scripts, inspect the exported bucket. A successful JSON or jq export exits 0 even when a check failed.

```sh
bh pr checks 7 --json name,bucket --jq '.[] | [.name, .bucket] | @tsv'
```

Cancelled checks have the bucket `cancel`. If no checks match, the command reports the missing checks and exits 1.

## Listing your issues

Use `@me` with `--assignee`, `--author` or `--mention`. A direct issue list looks up the signed-in login once and reuses it across filters and pages. With `--milestone`, `--type`, `--label` or `--search`, GitHub search resolves `@me`.

Use `--app dependabot` to list issues opened by a GitHub App. Pass the app slug without the `app/` prefix. Choose either `--app` or `--author`.

Use `--milestone "Sprint 1"` to search by title or `-m 4` to look up milestone number 4 and search by its title. A missing number stops the search with an error. A title with no matches returns an empty list.

Both forms support titles such as `🚀 deploy`, including when you repeat `--label`. If a title needs quoting and contains a format character such as a zero-width joiner, bh reports it as unsupported before searching.

Filter by issue type with `--type Bug` or quote a name with spaces, such as `--type "Feature request"`. This uses advanced issue search, which returns at most 1,000 matches per query.

```sh
bh issue list -R cli/cli --assignee @me --json number,title --jq '.[] | [.number, .title] | @tsv'
```

## Choosing an API method

```sh
bh api user --jq .login
bh api -X GET repos/cli/cli/issues -f state=open --paginate --jq '.[].title'
```

A REST call with fields or `--input` defaults to POST. Use `-X GET` to put fields in the query string. Use `-f` for a string, `-F` for typed values or file input, and `--input -` for a body from standard input. GraphQL uses POST. A GraphQL mutation can change data.

Check the exit status before using output from `api --paginate`. If a gzip checksum fails, bh stops at that page and exits with status 1. Plain output and `--slurp` can include bytes from the failed page, so the result may be incomplete or invalid JSON. With `--jq`, only earlier pages contribute output. `--silent` suppresses the response body.

Multi-step commands can make several requests. For example, creating a pull request and then adding reviewers can succeed at the first step and fail at the second. Check the repository before retrying a failed write.

## Limits

The client targets github.com. Interactive login, token printing, browser flows, local clone and sync, release asset transfers and extensions are outside this command set. Use [the configuration guide](coverage.md) for login options. The programs under `test/` may use upstream GitHub CLI versions as comparison targets. Those executables are separate from the build and runtime.

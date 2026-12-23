# Where this code comes from

bh was written by an AI agent that had the source of the GitHub CLI open. Everything it opened is under MIT or BSD-3-Clause, so bh is MIT, with those projects credited in [THIRD-PARTY.md](THIRD-PARTY.md). The list was made from the record of the work.

## Read for the code

**GitHub CLI** ([cli/cli](https://github.com/cli/cli), MIT), at 2.102.0. The same files again at 2.103.3 and 2.108.0 for what had changed:

| Files | Used in |
|---|---|
| `pkg/cmd/api/{api,http,fields,pagination}.go`, `api/{client,http_client}.go`, `pkg/cmd/auth/shared/writeable.go` | `src/api.blood`, `src/graphql.blood`, `src/place.blood`, `src/trouble.blood` |
| `api/{query_builder,export_pr,queries_pr,queries_pr_review,queries_issue,queries_comments,queries_projects_v2,queries_repo,queries_user,reaction_groups}.go` | `src/pulls.blood`, `src/checks.blood` |
| `pkg/cmd/pr/view/view.go`, `pkg/cmd/pr/list/{list,http}.go`, `pkg/cmd/pr/shared/{finder,lister,params}.go`, `pkg/cmd/issue/view/{view,http}.go`, `pkg/cmd/issue/shared/lookup.go`, `pkg/search/query.go`, `internal/featuredetection/feature_detection.go` | `src/pulls.blood` |
| `pkg/cmd/factory/{default,remote_resolver}.go`, `context/{context,remote}.go`, `git/{client,url,objects}.go`, `internal/ghrepo/repo.go`, `pkg/cmdutil/repo_override.go`, and go-gh's `pkg/ssh/ssh.go` | `src/checkout.blood` |
| `pkg/cmd/release/list/{list,http}.go`, `pkg/cmd/release/view/view.go`, `pkg/cmd/release/shared/fetch.go` | `src/release.blood` |
| `pkg/cmd/run/list/list.go`, `pkg/cmd/run/shared/shared.go`, `pkg/cmd/run/view/{view,logs,hint}.go`, `pkg/cmd/workflow/shared/shared.go`, `internal/safeurl` | `src/runs.blood`, `src/logs.blood`, `src/rest.blood` |
| `pkg/search/{query,searcher,result}.go`, `pkg/cmd/search/{issues,prs,shared}` | `src/search.blood` |
| `pkg/cmd/issue/list/{list,http}.go`, `pkg/cmd/issue/shared/display.go`, `pkg/cmd/pr/shared/{comments,display}.go` | `src/issues.blood`, `src/pulls.blood` |
| `pkg/cmd/pr/checks/{checks,aggregate,output}.go`, `pkg/cmd/pr/diff/diff.go` | `src/checks.blood` |
| `pkg/cmd/api/hint.go`, `pkg/cmd/pr/view/hint.go`, `pkg/cmd/event/shared/hint.go`, the event client's `SupportedHost` | `src/hint.blood` |
| `internal/config/{config,refreshable}.go`, `internal/agents/detect.go`, `pkg/cmd/factory/default.go`, `internal/build/build.go` | `src/conf.blood`, `src/version.blood` |
| `pkg/cmd/root/root.go`, `internal/ghcmd/cmd.go`, `pkg/cmdutil/{json_flags,args,file_input}.go` | `src/args.blood`, `src/main.blood`, `src/trouble.blood` |
| `pkg/iostreams/{iostreams,content}.go`, `internal/tableprinter/table_printer.go`, `internal/text/text.go` | output in all commands |
| `internal/telemetry/telemetry.go`, `go.mod` | nothing: to see what a call does besides, and which versions of the libraries are inside |

**go-keyring** ([zalando/go-keyring](https://github.com/zalando/go-keyring), MIT), at 0.2.9: `keyring_unix.go`, `keyring_darwin.go` and `secret_service/secret_service.go`, to ask for the same entry in the same order. **godbus** ([godbus/dbus](https://github.com/godbus/dbus), BSD-2-Clause), at 5.2.2: `conn.go`, `conn_other.go`, `auth.go` and `transport_unix.go`, to find the same bus. Both for `src/keyring.blood`. Its messages follow the D-Bus specification and the Secret Service API.

**go-gh** ([cli/go-gh](https://github.com/cli/go-gh), MIT), at 2.16.1, and what changed up to 2.17.1: `pkg/jq/jq.go`, `pkg/asciisanitizer/sanitizer.go`, `pkg/auth/auth.go`, `pkg/api/{http_client,cache,errors}.go`, `pkg/config/config.go`, `pkg/tableprinter/table.go`. Used in `src/jq_run.blood`, `src/json.blood`, `src/conf.blood`, `src/net.blood`, `src/trouble.blood` and `src/checks.blood`.

**gojq** ([itchyny/gojq](https://github.com/itchyny/gojq), MIT), at 0.12.19 and 0.12.20: `builtin.jq`, `func.go`, `compare.go`, `operator.go`, `encoder.go`, `compiler.go`, `number.go`, `error.go`, `preview.go`, parts of `execute.go` and `lexer.go`, the precedence table and some rules of `parser.go.y`, and `CHANGELOG.md`. Used in `src/jq_parse.blood`, `src/jq_run.blood`, `src/jq_regex.blood` and `src/json.blood`.

**Go** (BSD-3-Clause), at 1.23 and 1.27.1: `src/sort/{sort,slice,zsortfunc}.go`, and parts of `src/encoding/json` for the words of its errors: `v2_scanner.go`, `v2_inject.go`, `jsontext/errors.go`, `internal/jsonwire/{decode,wire}.go`. Those are followed in `src/trouble.blood`. `src/archive/zip/reader.go`, also at 1.27.5, was read to see which files Go takes. `src/unzip.blood` looks for the list of files in the same order and leaves whatever Go could read differently to the original. The sort in `src/checks.blood` is a port: `gh pr checks` compares in a way that isn't a consistent order, so its output depends on the algorithm.

**Blood** ([anomalyco/blood](https://github.com/anomalyco/blood), MIT): the guides, the standard library, the packages `http`, `tls`, `regex`, `zip` and `jni`, and the example `bjq`.

**The same owner's other projects**: `static/mem.c`, `static/alloc.c` and the steps of `build.sh` come from the sed and jq replacements. The shape of `src/tls.blood` comes from bapi, a proxy in Blood. Two files of the curl replacement and two of the coreutils replacement were read once, to see how they start another program; nothing was taken but the way a foreign function is declared.

**AWS-LC** ([aws/aws-lc](https://github.com/aws/aws-lc), Apache-2.0 or ISC), at 5.19.0: its public headers and, to learn what it checks by itself, parts of `crypto/x509` and `ssl/ssl_{buffer,lib}.cc`. `tls/tls.c` calls it; nothing was copied.

## Not read

- The tests of the GitHub CLI, go-gh and gojq. Their lines were counted, no more.
- The source of OpenSSL, and of any other TLS client.
- `shurcooL/graphql` and `google/shlex`.
- For cobra and pflag (Apache-2.0 and BSD-3-Clause), the rest of Go's `encoding/json` (BSD-3-Clause) and the YAML library in go-gh (MIT and Apache-2.0), no record was found that they were opened. `src/args.blood`, `src/json.blood` and `src/conf.blood` follow what gh does with them.

An AI model also knows such projects from its training. What it wrote from there was checked against gh by running both.

## Only run, for the tests and the measurements

gh itself, gojq through go-gh, and graphql-core. `test/setup.sh` and `test/jq.sh` fetch them. The other clients in `bench/rivals.sh` are only run too. In gcli (BSD-2-Clause), gh-rs and gitar (MIT) a few lines were looked up to learn where they take their settings from and which header they send.

No test and no test file of another project is in this repository.

# Third parties

bh is MIT licensed, see [LICENSE](LICENSE). It copies the behaviour of these projects, in places step for step, after reading their source. [ORIGINS.md](ORIGINS.md) says which files.

| Project | Copyright | License | In bh |
|---|---|---|---|
| [GitHub CLI](https://github.com/cli/cli) | 2019 GitHub Inc. | [MIT](licenses/cli.txt) | commands, queries, messages, settings, output |
| [go-gh](https://github.com/cli/go-gh) | 2021 GitHub Inc. | [MIT](licenses/go-gh.txt) | settings, tokens, escape sequences, tables, `--jq` output |
| [gojq](https://github.com/itchyny/gojq) | 2019-2026 itchyny | [MIT](licenses/gojq.txt) | `--jq` |
| [Go](https://go.dev) | 2009 The Go Authors | [BSD-3-Clause](licenses/go.txt) | the sort in `src/checks.blood` |
| [Blood](https://github.com/anomalyco/blood) | 2026 Anomaly | [MIT](licenses/blood.txt) | its standard library and its `regex` package are built into the program |
| [Unicode](https://www.unicode.org) data, through Blood | 1991-2026 Unicode, Inc. | [Unicode License V3](licenses/unicode.txt) | character tables |

Blood lists what it took from others in its [THIRD-PARTY-NOTICES.md](https://github.com/anomalyco/blood/blob/main/THIRD-PARTY-NOTICES.md).

OpenSSL 3 is used where the system has it. It is opened at run time and is no part of bh.

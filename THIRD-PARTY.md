# Third parties

bh is MIT licensed, see [LICENSE](LICENSE). It copies the behaviour of these projects, in places step for step, after reading their source. [ORIGINS.md](ORIGINS.md) says which files.

| Project | Copyright | License | In bh |
|---|---|---|---|
| [GitHub CLI](https://github.com/cli/cli) | 2019 GitHub Inc. | [MIT](licenses/cli.txt) | commands, queries, messages, settings, output |
| [go-gh](https://github.com/cli/go-gh) | 2021 GitHub Inc. | [MIT](licenses/go-gh.txt) | settings, tokens, escape sequences, tables, `--jq` output |
| [go-keyring](https://github.com/zalando/go-keyring) | 2016 Zalando SE | [MIT](licenses/go-keyring.txt) | which entry of the keyring is asked for, and in which order |
| [godbus](https://github.com/godbus/dbus) | 2013 Georg Reinke, Google | [BSD-2-Clause](licenses/godbus.txt) | where the session bus is looked for |
| [gojq](https://github.com/itchyny/gojq) | 2019-2026 itchyny | [MIT](licenses/gojq.txt) | `--jq` |
| [Go](https://go.dev) | 2009 The Go Authors | [BSD-3-Clause](licenses/go.txt) | the sort in `src/checks.blood`, and which zip files `src/unzip.blood` takes |
| [Blood](https://github.com/anomalyco/blood) | 2026 Anomaly | [MIT](licenses/blood.txt) | its standard library and its package `regex` are built into the program |
| [AWS-LC](https://github.com/aws/aws-lc) 5.19.0 | Amazon.com, Inc., Google Inc., the OpenSSL Project and others | [Apache-2.0 or ISC, and others](licenses/aws-lc.txt) | TLS and certificates, linked into the program |
| [musl](https://musl.libc.org) 1.2.6 | 2005-2020 Rich Felker and others | [MIT](licenses/musl.txt) | the C library, linked into the program |
| [Unicode](https://www.unicode.org) data, through Blood | 1991-2026 Unicode, Inc. | [Unicode License V3](licenses/unicode.txt) | character tables |

Blood lists what it took from others in its [THIRD-PARTY-NOTICES.md](https://github.com/anomalyco/blood/blob/main/THIRD-PARTY-NOTICES.md).

The program for Linux is also linked with GCC's `libgcc`, and AWS-LC is compiled with the headers of its C++ library. Both are under the GPL with the [GCC Runtime Library Exception](https://www.gnu.org/licenses/gcc-exception-3.1.html), which leaves the license of the result alone.

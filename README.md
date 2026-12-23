<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="bh" height="56">
</picture>

The reading half of the [GitHub CLI](https://github.com/cli/cli), written in [Blood](https://blood-lang.org). It answers the reads that coding agents make most, with the same output as `gh`, and hands every other call to the original.

## How much faster

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">
  <img src="docs/numbers-light.svg" alt="View a pull request: 4.7 ms, gh 40. Its checks: 4.4, gh 39. Its diff: 4.9, gh 41. List 1,000 with --jq: 21, gh 244. The same view, 25 ms away: 77, gh 116. Memory for that list: 24 MB, gh 92." width="760">
</picture>

<!-- numbers -->
Milliseconds, the lowest wins:

| | bh | gh | gh-rs | gitar | cha | gcli | hub | octo | curl | xh | restish | against the best other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| api, one repository | 5.4 | 44.9 | 29.4 |  |  |  | 32.4 |  | 24.1 | 29.8 | 33.2 | **4.5x faster** than curl |
| api, one repository, --jq | 5.8 | 40.2 | 28.9 |  |  |  | 31.6 |  | 20.2 | 29.8 | 31.1 | **3.5x faster** than curl |
| api, 100 pull requests | 6.3 | 55.4 | 39.6 |  |  |  | 32.6 |  | 21.4 | 39.8 | 77.9 | **3.4x faster** than curl |
| api, 100 pull requests, --jq | 6.6 | 74.2 | 50.5 |  |  |  | 40.0 |  | 28.4 | 38.8 | 84.1 | **4.3x faster** than curl |
| api, 1000 pull requests | 16.1 | 131 | 158 |  |  |  | 45.0 |  | 29.5 | 41.7 | 406 | **1.8x faster** than curl |
| api, 1000 pull requests, --jq | 22.5 | 262 | 263 |  |  |  | 118 |  | 116 | 142 | 468 | **5.2x faster** than curl |
| api --paginate, 10 pages, --jq | 10.0 | 109 | 108 |  |  |  | 52.9 |  |  |  |  | **5.3x faster** than hub |
| pr view, title, state and text | 5.4 | 38.9 | 6.7 | 4.0 | 20.2 | 19.9 | 30.4 | 78.9 |  |  |  | 1.4x slower than gitar |
| pr list, 30 | 5.9 | 40.9 | 10.6 | 6.2 | 188 | 21.8 | 32.8 | 81.3 |  |  |  | level with gitar |
| pr diff, 300 KB | 5.1 | 42.0 | 27.5 |  | 56.1 |  |  |  | 20.5 |  |  | **4.0x faster** than curl |
| issue view, with 30 comments | 5.0 | 41.5 |  |  | 26.2 | 19.5 |  |  |  |  |  | **3.9x faster** than gcli |
| pr checks | 4.9 | 41.0 |  |  | 24.6 |  |  |  |  |  |  | **5.0x faster** than cha |
| --version | 0.8 | 23.2 | 1.3 | 1.4 | 1.2 | 4.4 | 3.0 | 49.0 | 4.7 | 1.1 | 17.4 | **1.3x faster** than xh |
| handed over to gh | 24.2 | 22.9 |  |  |  |  |  |  |  |  |  | 1.1x slower than gh |
| pr view, title, state and text, 25 ms away | 77.1 | 114 | 105 | 76.8 | 118 | 81.6 | 103 | 159 |  |  |  | level with gitar |
| pr diff, 300 KB, 25 ms away | 101 | 166 | 197 |  | 249 |  |  |  | 108 |  |  | level with curl |
| Memory for `pr view`, MB | 9.6 | 44.7 | 9.7 | 9.2 | 13.2 | 14.0 | 13.0 | 28.4 |  |  |  | level with gitar |
| Size on disk, MB | 2.4 | 41.7 | 13.9 | 10.6 | 5.7 | 0.5 | 9.8 | 11.9 | 0.3 | 11.2 | 33.5 | |

Fastest of all in 28 of 44 rows, level in 12, behind in 4. Least memory in 22 of 44 rows, level in 16, behind in 6.
<!-- /numbers -->

Two kinds of rows are lost. `gitar` views a nearby pull request 1.4 ms sooner, since it has its own TLS library and list of authorities built in; bh uses the system's, which takes 1.5 ms to start, and at any distance that hides behind the connection. It also prints only the title, branch and author. And a call that bh hands over to gh costs about a millisecond more than gh alone. Most of that is starting the program, and no way to shorten it has been found yet.

Columns without a number: that client can't do it. `curl`, `xh`, `hub`, `octo` and `restish` filter with `jq` or `jaq`, whichever is faster.

A call spends most of its time on the network, and that is the same for all: GitHub takes 300 to 450 ms for each request. These are the times the programs themselves add, against a stand-in for GitHub on the same machine, over real TLS, or 25 ms away where it says so. [docs/numbers.md](docs/numbers.md) has every row, what each rival does differently, and how to measure again.

## Build

```sh
./build.sh linux gh        # needs Blood 0.0.19 and clang
export PATH=$PWD:$PATH     # ahead of the original, which has to stay installed
gh pr view 1 -R cli/cli --json title,state
```

It uses gh's own login and settings. A token that gh keeps in the system's keychain isn't read, so those calls run the original. The original is looked for in `/usr/bin`, `/opt/homebrew/bin` and `/usr/local/bin`, or at `BLOOD_GH_ORIGINAL`. `BLOOD_TOOLS_OFF=1` sends every call there. macOS builds with `./build.sh mac-ir` and `mac-link`, but has not been run.

## What it answers

- `gh api` for reading, with `--jq`, `--paginate`, `--slurp`, `--silent` and `-H "Accept: ..."`
- `gh api graphql` with documents that only hold queries
- `gh pr view`, `gh pr list` and `gh issue view` with `--json` and `--jq`
- `gh pr checks` and `gh pr diff`

All with the repository named by `-R` or a link, when the output is not a terminal, and when the original is gh 2.102.0, 2.103.3 or 2.108.0. Those are the versions it was compared with.

Everything else becomes the original before anything is printed: whatever could change something on GitHub, other commands and flags, other versions, other hosts, proxies and unusual settings. [docs/coverage.md](docs/coverage.md) has the details, and where your token goes.

## GitHub's limits

An account may make 5,000 REST requests an hour and spend 5,000 points on GraphQL. bh never uses more of either than gh does for the same call, also when the call fails:

| | bh | gh |
|---|---|---|
| `pr checks` | 1 point | 2 points |
| `pr diff` | 1 request | 1 request, 1 point |
| `api`, `api graphql`, `pr view`, `pr list`, `issue view` | the same as gh | |

One exception: `pr diff` for a pull request that doesn't exist costs one request more. The tests count every call and accept no other.

## Tests

`test/all.sh` fetches the three versions of gh and compares both programs on made-up data: output, errors and exit codes, what each call costs of GitHub's limits, `--jq` against gh's own on 200,000 random filters, certificates, broken replies. It needs no login and no root.

## License

[MIT](LICENSE). bh was written with the source of gh and others open; [ORIGINS.md](ORIGINS.md) says what was read, [THIRD-PARTY.md](THIRD-PARTY.md) has their licenses. It is not made or endorsed by GitHub.

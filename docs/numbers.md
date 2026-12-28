# Numbers

## Quoted search recheck

The offline issue and PR list fixture in [test/issue_me.py](../test/issue_me.py) exercises 12 search expressions per command. With 110 synthetic matches and a limit of 101, bh matched gh 2.103.3 on exit status, stdout, stderr, search text, offsets and requested page sizes. The previous build (`093bced`) rejected quoted labels alongside `is:closed` and added a conflicting open filter for `is:"closed"`.

The table shows median wall time in milliseconds for `-L 101 --json number` with `--search 'is:closed label:bug'` or `--search 'is:closed label:"good first issue"'`. Each case used a warmup and 18 timed rounds with rotating command order. Every timed call passed the same output and paging checks. Both bh builds used Blood 0.0.22 and clang -O1 with TLS disabled. All processes shared one pinned Linux core and a local Unix socket.

| Search | bh before | bh after | gh |
|---|---:|---:|---:|
| PR, single word | 4.25 | 3.81 | 64.77 |
| Issue, single word | 4.26 | 4.21 | 65.83 |
| PR, quoted label | unsupported | 4.08 | 61.75 |
| Issue, quoted label | unsupported | 4.34 | 64.56 |

The quoted cases have no valid baseline timing. The small changes on existing searches do not establish a speedup. These measurements exclude network latency and TLS.

## Standalone benchmarks (`00662bb`)

The [four-core results](../bench/results/2026-12-26-00662bb.json) and [two-core results](../bench/results/2026-12-26-00662bb-second.json) cover two sets of sizes and queries. Build `00662bb` ran on a Boat VM with a loopback TLS server and no real account. The original `config list` row failed the output check. We used `bench/run.sh --only` to measure the other rows, then combined each set. The [configuration recheck](#configuration-recheck) reports that row separately.

The harness compares bh stdout and exit status with gh 2.108.0. For curl and jq it also accepts equivalent JSON. Each timed round alternates the program order. The tables show median wall time and CPU time in milliseconds and peak memory in MB. For a program comparison we call ratios between 0.91 and 1.10 a tie.

- gh took longer on all 46 measured rows. In the four-core set the geometric mean of gh time divided by bh time was 14.84 across 16 local rows and 1.65 across seven rows with 25 ms simulated round trips. In the two-core set it was 15.82 locally and 1.45 with 60 ms round trips.
- bh led curl or curl plus jq on 19 of 20 shared rows. The tie was a repository query with a jq filter at 60 ms round-trip latency, with 188 ms for bh and 204 ms for curl plus jq.
- Peak memory ranged from 2.2 to 19.9 MB for bh, 39.9 to 94.5 MB for gh and 13.4 to 52.1 MB for curl or curl with jq. The static bh executable including AWS-LC 5.19.0 and musl was 6.31 MB. The gh executable was 41.72 MB, curl 0.30 MB and jq 0.03 MB. Sizes exclude shared libraries.

In a separate randomized TLS comparison, 353 of 400 cases matched gh byte for byte. The other 47 included unsupported arguments and different error messages. None handed off to gh. These results measure a local server with simulated delays. Real GitHub response times vary.

### Primary set (4 cores, `2026-12-26-00662bb.json`)

| | bh | gh | curl + jq |
|---|---|---|---|
| api, one repository | 3.4 ms, 1.8 cpu, 5.0 MB | 54.2 ms, 70.7 cpu, 44.8 MB | 27.6 ms, 26.9 cpu, 13.4 MB |
| api, one repository, --jq | 3.4 ms, 2.0 cpu, 5.5 MB | 53.6 ms, 70.3 cpu, 44.7 MB | 27.7 ms, 29.6 cpu, 13.5 MB |
| api, 30 pull requests, --jq | 3.9 ms, 2.5 cpu, 6.0 MB | 62.3 ms, 81.3 cpu, 46.0 MB | 30.4 ms, 33.7 cpu, 13.5 MB |
| api, 100 pull requests | 4.8 ms, 3.5 cpu, 5.5 MB | 61.7 ms, 78.0 cpu, 44.6 MB | 26.4 ms, 25.7 cpu, 13.6 MB |
| api, 100 pull requests, --jq | 6.0 ms, 4.5 cpu, 7.2 MB | 81.2 ms, 107.8 cpu, 48.4 MB | 48.1 ms, 52.2 cpu, 13.6 MB |
| api, 1000 pull requests | 17.9 ms, 16.3 cpu, 8.0 MB | 159 ms, 180.3 cpu, 44.7 MB | 34.0 ms, 33.4 cpu, 13.6 MB |
| api, 1000 pull requests, --jq | 27.0 ms, 25.5 cpu, 19.9 MB | 301 ms, 380.7 cpu, 94.5 MB | 167 ms, 183.0 cpu, 52.1 MB |
| api --paginate, 10 pages | 12.2 ms, 8.8 cpu, 6.3 MB | 154 ms, 199.0 cpu, 49.0 MB |  |
| api graphql | 3.4 ms, 1.9 cpu, 5.1 MB | 52.3 ms, 67.6 cpu, 44.9 MB | 25.7 ms, 25.2 cpu, 13.5 MB |
| pr view, title and state | 3.0 ms, 1.7 cpu, 5.5 MB | 49.6 ms, 65.7 cpu, 44.9 MB |  |
| pr view, 250 comments | 10.8 ms, 8.8 cpu, 9.5 MB | 64.8 ms, 93.8 cpu, 47.2 MB |  |
| pr list | 3.1 ms, 1.8 cpu, 5.3 MB | 50.5 ms, 65.5 cpu, 44.9 MB |  |
| pr checks | 2.7 ms, 1.5 cpu, 5.3 MB | 47.6 ms, 62.7 cpu, 45.3 MB |  |
| pr diff, 300 KB | 2.9 ms, 1.7 cpu, 5.8 MB | 44.7 ms, 58.1 cpu, 45.4 MB |  |
| issue view, with comments | 3.2 ms, 2.1 cpu, 5.8 MB | 51.3 ms, 67.2 cpu, 45.0 MB |  |
| read a setting | 0.5 ms, 0.5 cpu, 2.2 MB | 30.4 ms, 42.3 cpu, 39.9 MB |  |
| api, one repository, --jq, 25 ms away | 76.2 ms, 2.1 cpu, 5.5 MB | 119 ms, 63.4 cpu, 44.7 MB | 87.2 ms, 28.0 cpu, 13.5 MB |
| api, 100 pull requests, --jq, 25 ms away | 77.2 ms, 3.6 cpu, 7.2 MB | 132 ms, 80.7 cpu, 48.3 MB | 112 ms, 38.3 cpu, 13.6 MB |
| api --paginate, 10 pages, 25 ms away | 305 ms, 9.4 cpu, 6.3 MB | 432 ms, 182.9 cpu, 48.8 MB |  |
| pr view, title and state, 25 ms away | 75.6 ms, 1.9 cpu, 5.5 MB | 113 ms, 52.5 cpu, 44.7 MB |  |
| pr view, 250 comments, 25 ms away | 132 ms, 9.0 cpu, 9.5 MB | 197 ms, 79.0 cpu, 47.0 MB |  |
| pr checks, 25 ms away | 75.4 ms, 1.9 cpu, 5.3 MB | 137 ms, 53.5 cpu, 45.3 MB |  |
| pr diff, 300 KB, 25 ms away | 76.1 ms, 2.4 cpu, 5.8 MB | 164 ms, 59.5 cpu, 45.2 MB |  |

### Second set (2 cores, alternate sizes and queries, `2026-12-26-00662bb-second.json`)

| | bh | gh | curl + jq |
|---|---|---|---|
| api, one repository | 1.7 ms, 1.0 cpu, 5.0 MB | 35.0 ms, 39.7 cpu, 45.4 MB | 17.6 ms, 17.3 cpu, 13.4 MB |
| api, one repository, --jq | 2.2 ms, 1.2 cpu, 5.5 MB | 42.4 ms, 48.1 cpu, 45.5 MB | 20.9 ms, 22.2 cpu, 13.4 MB |
| api, 12 pull requests, --jq | 2.3 ms, 1.4 cpu, 5.7 MB | 42.7 ms, 48.2 cpu, 46.0 MB | 21.7 ms, 23.6 cpu, 13.5 MB |
| api, 37 pull requests | 2.6 ms, 1.6 cpu, 5.5 MB | 41.1 ms, 45.7 cpu, 45.4 MB | 19.9 ms, 19.3 cpu, 13.6 MB |
| api, 37 pull requests, --jq | 3.0 ms, 1.9 cpu, 6.1 MB | 49.8 ms, 56.6 cpu, 46.9 MB | 26.6 ms, 28.5 cpu, 13.5 MB |
| api, 700 pull requests | 13.3 ms, 11.8 cpu, 7.2 MB | 115 ms, 119.7 cpu, 45.7 MB | 30.8 ms, 30.2 cpu, 13.6 MB |
| api, 700 pull requests, --jq | 15.2 ms, 13.6 cpu, 16.0 MB | 187 ms, 219.4 cpu, 78.5 MB | 99.9 ms, 109.8 cpu, 37.5 MB |
| api --paginate, 7 pages | 5.6 ms, 3.4 cpu, 5.7 MB | 71.4 ms, 81.2 cpu, 47.2 MB |  |
| api graphql | 2.6 ms, 1.6 cpu, 5.1 MB | 43.4 ms, 49.6 cpu, 45.5 MB | 22.7 ms, 22.2 cpu, 13.4 MB |
| pr view, title and state | 3.5 ms, 2.0 cpu, 5.5 MB | 59.7 ms, 69.8 cpu, 45.9 MB |  |
| pr view, 130 comments | 9.0 ms, 6.8 cpu, 7.7 MB | 71.7 ms, 82.6 cpu, 46.7 MB |  |
| pr list | 3.4 ms, 1.8 cpu, 5.3 MB | 55.5 ms, 63.0 cpu, 45.5 MB |  |
| pr checks | 3.8 ms, 2.1 cpu, 5.3 MB | 61.3 ms, 69.9 cpu, 46.4 MB |  |
| pr diff, 500 KB | 8.0 ms, 4.5 cpu, 6.2 MB | 90.1 ms, 101.5 cpu, 46.5 MB |  |
| issue view, with comments | 5.3 ms, 2.9 cpu, 5.6 MB | 74.5 ms, 83.5 cpu, 45.2 MB |  |
| read a setting | 0.7 ms, 0.6 cpu, 2.2 MB | 47.0 ms, 54.4 cpu, 40.3 MB |  |
| api, one repository, --jq, 60 ms away | 188 ms, 3.5 cpu, 5.5 MB | 254 ms, 84.8 cpu, 46.2 MB | 204 ms, 38.6 cpu, 13.4 MB |
| api, 37 pull requests, --jq, 60 ms away | 188 ms, 4.8 cpu, 6.1 MB | 271 ms, 106.6 cpu, 46.7 MB | 214 ms, 53.7 cpu, 13.6 MB |
| api --paginate, 7 pages, 60 ms away | 560 ms, 7.5 cpu, 5.7 MB | 650 ms, 119.8 cpu, 47.1 MB |  |
| pr view, title and state, 60 ms away | 185 ms, 2.9 cpu, 5.5 MB | 240 ms, 68.9 cpu, 45.8 MB |  |
| pr view, 130 comments, 60 ms away | 252 ms, 7.9 cpu, 7.7 MB | 363 ms, 75.5 cpu, 46.4 MB |  |
| pr checks, 60 ms away | 187 ms, 3.3 cpu, 5.3 MB | 311 ms, 79.2 cpu, 46.2 MB |  |
| pr diff, 500 KB, 60 ms away | 186 ms, 3.6 cpu, 6.2 MB | 362 ms, 73.4 cpu, 46.1 MB |  |

---

## Configuration recheck

The old `config list` benchmark was called “handed over to gh”. It ran natively on `00662bb` but wrote only 34 of the expected 293 bytes with the default configuration. We corrected the defaults and the output for explicitly empty values in [`57cd891`](https://github.com/maria-rcks/bh/commit/57cd891dc1fd10ad17a84b836a9aed6619440716). The benchmark now calls this row “list settings”.

The table below is a separate run of the two local commands on the corrected binary. All four rows matched gh 2.108.0 in stdout and exit status. Each run alternates the two programs and discards the first sample. Times are medians in milliseconds.

| CPUs | Command | bh (ms) | gh (ms) | Timed calls per program |
|---:|---|---:|---:|---:|
| [4](../bench/results/2026-12-26-57cd891-primary.json) | `config get git_protocol` | 1.02 | 49.63 | 39 |
| [4](../bench/results/2026-12-26-57cd891-primary.json) | `config list` | 0.96 | 50.30 | 40 |
| [2](../bench/results/2026-12-26-57cd891-second.json) | `config get git_protocol` | 0.79 | 46.00 | 47 |
| [2](../bench/results/2026-12-26-57cd891-second.json) | `config list` | 0.84 | 48.88 | 43 |

After building `work/bin/bh` and running `test/setup.sh`, use `bench/run.sh --only setting` and `bench/run.sh --second --only setting`. The standalone guard also checked five configurations with no gh on PATH. A separate check compared the complete listing and 16 individual keys on four sets of defaults and overrides. All 68 checks matched. The earlier 400-case suite was not rerun.

## Historical earlier read-only rivals benchmarks (`3580c4a`)

These measurements predate standalone mode (`bench/results/2026-12-24-3580c4a-rivals.json` and `bench/results/2026-12-24-3580c4a-rivals-second.json`). They are preserved below for historical reference; the fallback paths they measured no longer exist in standalone `bh`.

Measured with `bench/run.sh --rivals` and `bench/run.sh --rivals --second`, which fetch and build the other clients first (`bench/rivals.sh` says what that needs); `bench/publish.py` wrote them here. `bench/results/` keeps all earlier JSON files alongside the current standalone results.

<!-- numbers -->
Fastest in 37 of 46 tests, tied in 7, behind in 2. Least memory in 44 of 46 tests, tied in 0, behind in 2.

Behind in time: handed over to gh, 1.1x behind gh; handed over to gh (second set), 1% behind gh.

Behind in memory: handed over to gh, 1% behind gh; handed over to gh (second set), 1% behind gh.

## What a call asks GitHub for

| | bh | gh | gh-rs | gitar | cha | gcli | hub | octo | curl | xh | restish |
|---|---|---|---|---|---|---|---|---|---|---|---|
| api, one repository | 1 REST | 1 REST | 1 REST |  |  |  | 1 REST |  | 1 REST | 1 REST | 1 REST |
| api, one repository, --jq | 1 REST | 1 REST | 1 REST |  |  |  | 1 REST |  | 1 REST | 1 REST | 1 REST |
| api, 100 pull requests | 1 REST | 1 REST | 1 REST |  |  |  | 1 REST |  | 1 REST | 1 REST | 1 REST |
| api, 100 pull requests, --jq | 1 REST | 1 REST | 1 REST |  |  |  | 1 REST |  | 1 REST | 1 REST | 1 REST |
| api, 1000 pull requests | 1 REST | 1 REST | 1 REST |  |  |  | 1 REST |  | 1 REST | 1 REST | 1 REST |
| api, 1000 pull requests, --jq | 1 REST | 1 REST | 1 REST |  |  |  | 1 REST |  | 1 REST | 1 REST | 1 REST |
| api --paginate, 10 pages, --jq | 10 REST | 10 REST | 10 REST |  |  |  | 10 REST |  |  |  |  |
| pr view, title, state and text | 1 GraphQL | 1 GraphQL | 1 REST | 1 REST | 1 REST | 1 REST | 1 REST | 1 REST |  |  |  |
| pr list, 30 | 1 GraphQL | 1 GraphQL | 1 REST | 1 REST | 1 REST | 1 REST | 1 REST | 1 REST |  |  |  |
| pr diff, 300 KB | 1 REST | 1 REST + 1 GraphQL | 1 REST |  | 1 REST |  |  |  | 1 REST |  |  |
| issue view, with 30 comments | 1 GraphQL | 1 GraphQL |  |  | 2 REST | 2 REST |  |  |  |  |  |
| pr checks | 1 GraphQL | 2 GraphQL |  |  | 3 REST |  |  |  |  |  |  |
| read a setting |  |  |  |  |  |  |  |  |  |  |  |
| handed over to gh |  |  |  |  |  |  |  |  |  |  |  |

## Size on disk

| program | MB |
|---|---|
| jq | 0.03 |
| curl | 0.30 |
| gcli | 0.45 |
| jaq | 4.41 |
| cha | 5.72 |
| bh | 5.98 |
| hub | 9.81 |
| gitar | 10.62 |
| xh | 11.16 |
| octo | 11.95 |
| gh-rs | 13.95 |
| github-mcp-server | 30.90 |
| restish | 33.54 |
| gh | 41.72 |

## Every row

| | program | ms | processor, ms | memory, MB |
|---|---|---|---|---|
| api, one repository | bh | 2.9 | 1.5 | 4.9 |
|  | curl | 22.4 | 21.6 | 13.9 |
|  | gh-rs | 31.3 | 30.0 | 11.2 |
|  | xh | 32.0 | 30.5 | 9.8 |
|  | hub | 33.9 | 38.4 | 13.0 |
|  | restish | 35.2 | 54.7 | 34.1 |
|  | gh | 48.4 | 73.6 | 44.4 |
| api, one repository, --jq | bh | 3.3 | 1.8 | 5.1 |
|  | curl | 24.0 | 25.3 | 13.8 |
|  | curl and jaq | 24.7 | 27.3 | 13.9 |
|  | gh-rs | 31.8 | 29.7 | 11.5 |
|  | xh and jaq | 33.3 | 35.6 | 11.1 |
|  | hub and jaq | 36.4 | 44.9 | 13.0 |
|  | restish and jaq | 40.7 | 62.8 | 33.9 |
|  | gh | 51.1 | 76.8 | 44.7 |
| api, 100 pull requests | bh | 4.0 | 2.7 | 5.3 |
|  | curl | 23.0 | 22.4 | 13.8 |
|  | hub | 33.3 | 37.6 | 13.0 |
|  | xh | 36.5 | 35.7 | 11.1 |
|  | gh-rs | 44.7 | 43.4 | 18.4 |
|  | gh | 56.0 | 76.7 | 44.5 |
|  | restish | 75.7 | 126 | 51.9 |
| api, 100 pull requests, --jq | bh | 5.0 | 3.8 | 6.8 |
|  | curl and jaq | 30.3 | 34.3 | 17.0 |
|  | curl | 34.8 | 38.2 | 13.8 |
|  | hub and jaq | 39.9 | 50.6 | 17.0 |
|  | xh and jaq | 42.1 | 44.5 | 17.0 |
|  | gh-rs | 52.5 | 51.5 | 25.3 |
|  | gh | 62.6 | 91.2 | 48.6 |
|  | restish and jaq | 77.6 | 130 | 52.7 |
| api, 1000 pull requests | bh | 13.6 | 12.3 | 8.0 |
|  | curl | 29.3 | 28.6 | 14.0 |
|  | hub | 39.3 | 43.8 | 12.9 |
|  | xh | 44.0 | 44.2 | 22.0 |
|  | gh | 133 | 154 | 44.6 |
|  | gh-rs | 156 | 155 | 85.0 |
|  | restish | 363 | 626 | 218.5 |
| api, 1000 pull requests, --jq | bh | 24.3 | 22.0 | 19.6 |
|  | hub and jaq | 116 | 138 | 73.0 |
|  | curl and jaq | 119 | 138 | 73.1 |
|  | xh and jaq | 135 | 141 | 73.1 |
|  | curl | 149 | 164 | 52.2 |
|  | gh | 265 | 369 | 92.6 |
|  | gh-rs | 281 | 280 | 150.1 |
|  | restish and jaq | 462 | 762 | 221.6 |
| api --paginate, 10 pages, --jq | bh | 8.6 | 6.2 | 5.9 |
|  | hub and jaq | 54.0 | 70.3 | 13.2 |
|  | gh | 123 | 171 | 49.7 |
|  | gh-rs | 127 | 124 | 53.1 |
| pr view, title, state and text | gitar, its cache | 2.1 | 2.1 | 7.8 |
|  | bh | 2.5 | 1.3 | 5.0 |
|  | gitar | 4.1 | 3.1 | 9.6 |
|  | gh-rs | 6.5 | 5.3 | 10.8 |
|  | cha | 18.5 | 17.5 | 13.7 |
|  | gcli | 18.8 | 18.1 | 13.9 |
|  | hub | 29.2 | 32.5 | 13.1 |
|  | gh | 39.5 | 59.8 | 44.8 |
|  | octo and jaq | 71.0 | 139 | 28.8 |
| pr list, 30 | bh | 3.3 | 1.9 | 5.0 |
|  | gitar | 8.1 | 7.0 | 11.4 |
|  | gh-rs | 13.8 | 12.5 | 12.8 |
|  | gcli | 23.0 | 22.2 | 14.0 |
|  | hub | 39.5 | 45.6 | 14.3 |
|  | gh | 49.5 | 68.8 | 44.6 |
|  | octo and jaq | 120 | 243 | 29.5 |
|  | cha | 186 | 184 | 47.3 |
| pr diff, 300 KB | bh | 3.6 | 2.0 | 5.4 |
|  | curl | 25.3 | 24.5 | 13.9 |
|  | gh-rs | 29.9 | 28.5 | 11.6 |
|  | gh | 54.4 | 81.0 | 44.8 |
|  | cha | 63.4 | 62.0 | 39.5 |
| issue view, with 30 comments | bh | 3.6 | 2.1 | 5.4 |
|  | gcli | 23.4 | 22.3 | 14.0 |
|  | cha | 28.7 | 25.9 | 14.7 |
|  | gh | 53.2 | 77.6 | 44.8 |
| pr checks | bh | 3.6 | 2.0 | 4.9 |
|  | cha | 29.4 | 25.9 | 14.1 |
|  | gh | 55.9 | 82.8 | 45.2 |
| --version | bh | 0.8 | 0.8 | 2.6 |
|  | xh | 1.4 | 1.4 | 4.9 |
|  | cha | 1.6 | 1.5 | 5.0 |
|  | gh-rs | 1.7 | 1.6 | 5.7 |
|  | gitar | 1.7 | 1.6 | 5.6 |
|  | hub | 4.2 | 4.7 | 7.6 |
|  | gcli | 6.2 | 6.2 | 10.1 |
|  | curl | 7.4 | 7.3 | 11.9 |
|  | restish | 22.5 | 34.5 | 29.2 |
|  | gh | 34.1 | 55.3 | 39.8 |
|  | github-mcp-server | 50.1 | 93.7 | 34.5 |
|  | octo | 62.5 | 137 | 25.0 |
| read a setting | bh | 0.6 | 0.6 | 2.9 |
|  | gh | 28.8 | 48.3 | 39.8 |
| handed over to gh | gh | 30.8 | 50.7 | 39.9 |
|  | bh | 35.4 | 57.5 | 40.0 |
| mcp, one pull request | MCP server, running | 1.1 |  | 47.6 |
|  | MCP server, started for it | 119 |  | 47.6 |
| api, one repository, --jq, 25 ms away | bh | 76.2 | 2.0 | 5.1 |
|  | curl and jaq | 85.3 | 25.2 | 13.9 |
|  | curl | 89.6 | 30.9 | 13.8 |
|  | gh-rs | 104 | 29.5 | 11.7 |
|  | restish and jaq | 105 | 55.1 | 34.0 |
|  | xh and jaq | 107 | 34.7 | 11.0 |
|  | hub and jaq | 110 | 47.2 | 13.0 |
|  | gh | 124 | 76.2 | 43.9 |
| api, 100 pull requests, --jq, 25 ms away | bh | 77.8 | 3.7 | 6.8 |
|  | curl and jaq | 111 | 38.1 | 17.1 |
|  | curl | 111 | 35.3 | 13.8 |
|  | hub and jaq | 125 | 47.9 | 17.1 |
|  | gh | 129 | 87.5 | 48.7 |
|  | xh and jaq | 132 | 41.5 | 17.1 |
|  | restish and jaq | 163 | 120 | 52.6 |
|  | gh-rs | 559 | 54.0 | 25.3 |
| api --paginate, 10 pages, --jq, 25 ms away | bh | 308 | 9.9 | 5.9 |
|  | hub and jaq | 373 | 113 | 13.2 |
|  | gh | 413 | 168 | 49.0 |
|  | gh-rs | 1446 | 141 | 53.0 |
| pr view, title, state and text, 25 ms away | gitar, its cache | 3.7 | 3.6 | 7.9 |
|  | bh | 78.8 | 3.7 | 5.0 |
|  | gitar | 81.3 | 6.2 | 9.5 |
|  | gcli | 90.7 | 35.3 | 13.9 |
|  | gh-rs | 117 | 13.9 | 10.9 |
|  | hub | 135 | 83.3 | 13.1 |
|  | cha | 142 | 40.8 | 13.7 |
|  | gh | 149 | 113 | 45.2 |
|  | octo and jaq | 228 | 282 | 29.5 |
| pr list, 30, 25 ms away | bh | 81.3 | 4.6 | 5.0 |
|  | gitar | 86.9 | 11.0 | 11.4 |
|  | hub | 131 | 71.5 | 14.5 |
|  | gh | 155 | 116 | 45.6 |
|  | octo and jaq | 240 | 328 | 30.1 |
|  | gcli | 242 | 39.4 | 14.1 |
|  | gh-rs | 245 | 22.7 | 12.9 |
|  | cha | 836 | 320 | 47.2 |
| pr diff, 300 KB, 25 ms away | bh | 79.3 | 4.1 | 5.4 |
|  | curl | 117 | 32.8 | 13.9 |
|  | gh | 198 | 116 | 45.3 |
|  | gh-rs | 211 | 40.5 | 11.5 |
|  | cha | 271 | 87.3 | 39.5 |
| issue view, with 30 comments, 25 ms away | bh | 76.6 | 2.6 | 5.4 |
|  | gcli | 108 | 22.9 | 13.9 |
|  | gh | 123 | 72.5 | 44.8 |
|  | cha | 229 | 33.2 | 14.8 |
| pr checks, 25 ms away | bh | 79.1 | 3.3 | 4.9 |
|  | gh | 166 | 98.8 | 45.7 |
|  | cha | 338 | 41.3 | 14.1 |
| mcp, one pull request, 25 ms away | MCP server, running | 28.4 |  | 48.7 |
|  | MCP server, started for it | 259 |  | 48.7 |

## Other sizes, two processors

The same with other contents and sizes, which weren't looked at while making bh faster.

| | program | ms | processor, ms | memory, MB |
|---|---|---|---|---|
| api, one repository | bh | 5.4 | 2.7 | 4.9 |
|  | curl | 33.5 | 31.9 | 13.8 |
|  | gh-rs | 41.7 | 39.5 | 11.1 |
|  | xh | 43.0 | 41.4 | 9.8 |
|  | hub | 47.2 | 50.6 | 13.4 |
|  | restish | 58.9 | 69.3 | 34.7 |
|  | gh | 82.9 | 97.6 | 46.0 |
| api, one repository, --jq | bh | 4.7 | 2.4 | 5.1 |
|  | curl | 38.0 | 39.8 | 13.8 |
|  | curl and jaq | 38.6 | 42.2 | 13.9 |
|  | xh and jaq | 42.4 | 45.7 | 11.0 |
|  | gh-rs | 43.5 | 41.0 | 11.5 |
|  | hub and jaq | 46.4 | 51.0 | 13.4 |
|  | restish and jaq | 60.3 | 76.3 | 34.7 |
|  | gh | 87.1 | 101 | 45.4 |
| api, 37 pull requests | bh | 7.5 | 4.2 | 5.4 |
|  | curl | 40.8 | 38.7 | 13.9 |
|  | xh | 46.8 | 42.2 | 10.4 |
|  | hub | 49.6 | 51.3 | 13.3 |
|  | gh-rs | 52.6 | 50.2 | 13.7 |
|  | restish | 101 | 127 | 41.2 |
|  | gh | 111 | 128 | 46.0 |
| api, 37 pull requests, --jq | bh | 8.0 | 4.5 | 5.6 |
|  | curl and jaq | 38.9 | 44.5 | 13.8 |
|  | curl | 43.6 | 45.9 | 13.8 |
|  | xh and jaq | 51.7 | 52.9 | 13.0 |
|  | hub and jaq | 55.1 | 62.9 | 13.3 |
|  | gh-rs | 64.7 | 62.5 | 16.6 |
|  | gh | 92.9 | 109 | 47.1 |
|  | restish and jaq | 102 | 132 | 41.0 |
| api, 700 pull requests | bh | 21.5 | 17.8 | 7.0 |
|  | curl | 54.9 | 53.6 | 13.8 |
|  | hub | 67.9 | 70.9 | 13.5 |
|  | xh | 69.6 | 69.8 | 18.5 |
|  | gh | 192 | 209 | 45.9 |
|  | gh-rs | 308 | 303 | 65.1 |
|  | restish | 693 | 937 | 188.9 |
| api, 700 pull requests, --jq | bh | 18.6 | 16.8 | 15.6 |
|  | curl and jaq | 128 | 147 | 55.1 |
|  | xh and jaq | 133 | 142 | 55.0 |
|  | hub and jaq | 141 | 158 | 55.1 |
|  | curl | 153 | 167 | 37.5 |
|  | gh | 235 | 285 | 78.5 |
|  | gh-rs | 415 | 413 | 108.6 |
|  | restish and jaq | 617 | 799 | 187.7 |
| api --paginate, 7 pages, --jq | bh | 7.0 | 3.5 | 5.3 |
|  | hub and jaq | 42.8 | 47.9 | 13.5 |
|  | gh-rs | 69.1 | 65.6 | 23.1 |
|  | gh | 85.6 | 96.8 | 47.1 |
| pr view, title, state and text | gitar, its cache | 2.4 | 2.3 | 7.8 |
|  | bh | 2.5 | 1.3 | 5.0 |
|  | gitar | 5.5 | 4.0 | 9.6 |
|  | gh-rs | 6.9 | 5.5 | 10.6 |
|  | cha | 19.3 | 18.2 | 13.7 |
|  | gcli | 20.0 | 19.1 | 13.9 |
|  | hub | 29.2 | 29.9 | 13.3 |
|  | gh | 51.1 | 58.1 | 45.7 |
|  | octo and jaq | 86.7 | 123 | 32.8 |
| pr list, 12 | bh | 2.1 | 1.2 | 5.0 |
|  | gitar | 5.9 | 4.7 | 11.5 |
|  | gh-rs | 7.0 | 5.8 | 11.6 |
|  | gcli | 18.4 | 18.1 | 14.1 |
|  | hub | 23.7 | 24.4 | 13.4 |
|  | gh | 37.2 | 42.4 | 45.4 |
|  | octo and jaq | 68.0 | 91.1 | 32.0 |
|  | cha | 172 | 171 | 47.2 |
| pr diff, 500 KB | bh | 2.2 | 1.3 | 5.6 |
|  | curl | 17.3 | 16.9 | 13.9 |
|  | gh-rs | 23.6 | 22.6 | 12.0 |
|  | gh | 36.7 | 40.0 | 46.3 |
|  | cha | 71.7 | 70.9 | 57.0 |
| issue view, with 12 comments | bh | 1.5 | 1.0 | 5.1 |
|  | gcli | 14.5 | 14.2 | 13.9 |
|  | cha | 16.8 | 15.7 | 13.8 |
|  | gh | 32.1 | 35.5 | 45.4 |
| pr checks | bh | 1.5 | 0.9 | 4.9 |
|  | cha | 18.3 | 17.0 | 13.9 |
|  | gh | 32.5 | 36.5 | 45.9 |
| --version | bh | 0.6 | 0.5 | 2.6 |
|  | xh | 0.9 | 0.9 | 4.9 |
|  | cha | 0.9 | 0.9 | 5.0 |
|  | gh-rs | 1.1 | 1.1 | 5.7 |
|  | gitar | 1.3 | 1.2 | 5.6 |
|  | hub | 2.9 | 3.1 | 7.6 |
|  | gcli | 4.3 | 4.2 | 10.1 |
|  | curl | 5.2 | 5.2 | 11.8 |
|  | restish | 17.4 | 20.2 | 30.1 |
|  | gh | 28.2 | 32.7 | 40.2 |
|  | github-mcp-server | 46.7 | 55.4 | 35.8 |
|  | octo | 51.3 | 71.0 | 28.3 |
| read a setting | bh | 0.4 | 0.4 | 2.9 |
|  | gh | 24.9 | 28.9 | 40.2 |
| handed over to gh | bh | 25.1 | 28.8 | 40.2 |
|  | gh | 25.5 | 29.5 | 40.3 |
| mcp, one pull request | MCP server, running | 0.5 |  | 47.5 |
|  | MCP server, started for it | 109 |  | 47.5 |
| api, one repository, --jq, 60 ms away | bh | 184 | 2.2 | 5.1 |
|  | curl | 192 | 23.3 | 13.9 |
|  | curl and jaq | 192 | 23.6 | 13.8 |
|  | hub and jaq | 210 | 33.3 | 13.2 |
|  | gh-rs | 210 | 28.1 | 11.6 |
|  | restish and jaq | 211 | 36.8 | 34.2 |
|  | xh and jaq | 212 | 32.2 | 11.0 |
|  | gh | 226 | 50.7 | 45.3 |
| api, 37 pull requests, --jq, 60 ms away | bh | 184 | 2.5 | 5.6 |
|  | curl and jaq | 194 | 26.7 | 13.9 |
|  | curl | 195 | 27.3 | 13.8 |
|  | hub and jaq | 213 | 39.2 | 13.3 |
|  | xh and jaq | 215 | 36.5 | 13.0 |
|  | gh | 232 | 58.0 | 46.6 |
|  | restish and jaq | 233 | 66.1 | 40.6 |
|  | gh-rs | 640 | 38.5 | 16.5 |
| api --paginate, 7 pages, --jq, 60 ms away | bh | 550 | 4.2 | 5.3 |
|  | hub and jaq | 584 | 50.0 | 13.3 |
|  | gh | 623 | 86.1 | 47.4 |
|  | gh-rs | 1087 | 61.0 | 23.2 |
| pr view, title, state and text, 60 ms away | gitar, its cache | 2.8 | 2.7 | 7.8 |
|  | bh | 184 | 2.3 | 5.0 |
|  | gitar | 187 | 5.2 | 9.6 |
|  | gcli | 194 | 22.4 | 13.9 |
|  | hub | 213 | 34.9 | 13.4 |
|  | gh | 237 | 63.8 | 45.9 |
|  | gh-rs | 253 | 9.1 | 10.7 |
|  | cha | 265 | 22.2 | 13.7 |
|  | octo and jaq | 277 | 139 | 33.0 |
| pr list, 12, 60 ms away | bh | 184 | 1.8 | 5.0 |
|  | gitar | 188 | 6.1 | 11.4 |
|  | hub | 210 | 31.2 | 13.7 |
|  | gh | 221 | 45.5 | 45.6 |
|  | octo and jaq | 258 | 105 | 30.8 |
|  | gh-rs | 369 | 6.5 | 11.4 |
|  | gcli | 554 | 22.3 | 14.1 |
|  | cha | 1594 | 179 | 47.2 |
| pr diff, 500 KB, 60 ms away | bh | 183 | 2.0 | 5.6 |
|  | curl | 251 | 20.4 | 13.8 |
|  | gh | 341 | 46.4 | 46.0 |
|  | gh-rs | 687 | 25.8 | 12.1 |
|  | cha | 739 | 81.5 | 56.9 |
| issue view, with 12 comments, 60 ms away | bh | 184 | 1.9 | 5.1 |
|  | gh | 223 | 47.4 | 44.9 |
|  | gcli | 252 | 20.1 | 14.0 |
|  | cha | 506 | 22.6 | 13.8 |
| pr checks, 60 ms away | bh | 185 | 2.9 | 4.9 |
|  | gh | 297 | 63.2 | 45.4 |
|  | cha | 757 | 29.7 | 14.0 |
| mcp, one pull request, 60 ms away | MCP server, running | 62.5 |  | 46.4 |
|  | MCP server, started for it | 286 |  | 46.4 |
<!-- /numbers -->

## How it was measured

Every call starts a program, sends its question and prints the answer. The programs take turns on the test machine, 16 threads of an AMD EPYC (family 26, model 2), on 24 December 2026, and the numbers are medians. The server is a stand-in on the same machine that speaks real TLS and sends compressed replies shaped like GitHub's from memory. In the rows that say so it is put 25 or 60 ms away. GitHub itself takes another 300 to 450 ms for each request, whoever asks. Memory is the peak of the largest process. Two runs of the same build differ by about 10% on calls under 10 ms, and more when the machine is restless, so less than 10% counts as level. Only times from one run are put side by side.

The row "read a setting" is new. It is `gh config get git_protocol`, which bh used to pass on and which stood for all such calls in "handed over to gh". bh answers it itself now, so that row has a call that is really passed on, `gh config list`. It can only be lost: bh has to start before it can hand over, which takes about half a millisecond.

Replies up to about 100 KB come a round trip sooner in the rows with a distance than they would over a real network, for every program that has room for them: packets between two programs on one machine are 64 KB large.

Before a row is measured, every program has to give the right answer: the same bytes or JSON as gh, or, where a client has a format of its own, all the facts that were asked for.

## Who is in it

| Program | Version | Written in | What it does differently |
|---|---|---|---|
| [gh](https://github.com/cli/cli) | 2.108.0 | Go | the original |
| [gh-rs](https://github.com/AkashPriyadarshii/gh-rs) | 0.3.0, e76ed8b | Rust | The nearest to gh: `api`, `pr`, `issue` with `--json` and `--jq`. Prints every field, indented, and asks for uncompressed replies. It couldn't open its keychain on the test machine, so it got the token in the variable meant for its tests, which spares it that step |
| [gitar](https://github.com/jordilin/gitar) | 1.1.14 | Rust | Prints a table with title, branch, author and date, without the text. Trusts a list of authorities built into it, so it was built again with the one of the test. By default it answers from a cache on disk without asking GitHub; that is shown but isn't counted, since the answer can be old |
| [cha](https://github.com/mintktkr/cha) | 0.2.0 | Bend | Its own field names, all values as text. Lists ask for 100 entries at least |
| [gcli](https://github.com/herrhotzenplotz/gcli) | 2.14.1 | C | Text for people. Asks for uncompressed replies. Its `diff` gets JSON instead of a diff, since it sends the wanted type in the wrong header, so it isn't in that row |
| [hub](https://github.com/mislav/hub) | 2.14.2 | Go | Formats of its own; with `jaq` for filters. No longer developed |
| [octo-cli](https://github.com/octo-cli/octo-cli) | 0.23.0 | Go | One command for each REST address, whole replies; with `jaq` to pick the fields |
| [restish](https://github.com/rest-sh/restish) | 2.3.0 | Go | Any REST API; prints JSON indented and in order |
| [xh](https://github.com/ducaale/xh) | 0.26.3 | Rust | Any HTTP address; with `jaq` for filters |
| curl | 8.5.0 | C | Any address; with `jq` 1.7 or [jaq](https://github.com/01mf02/jaq) 3.2.0, whichever was faster |

[GitHub's MCP server](https://github.com/github/github-mcp-server) 2.4.2 answers the same questions for agents, but it isn't a command: an agent keeps it running, with 46 MB and a connection that stays open. A question to a running server skips the start and two of the three round trips, which no program that starts for each call can match. Its two rows, `mcp`, stand beside the others and aren't counted. bh had such a helper once. It was taken out, because it kept the token in memory between calls.

Left out: `glab`, `tea`, `fj` and other clients that don't speak to GitHub; `gh-repo-cli`, `gaighcli` and other programs that start gh; `ghi`, `ok.sh` and `node gh`, which start Ruby, a shell and curl, or Node for each call; terminal interfaces such as `gh-dash` and `gitv`; and small clients that read neither pull requests nor any address, such as `gh-cli` by aslamplr, which is for repositories and secrets.

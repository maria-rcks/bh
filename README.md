<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="bh" height="56">
</picture>

A standalone GitHub client written in [Blood](https://blood-lang.org). Read pull requests, file issues, run workflows and call the GitHub API from one executable. No GitHub CLI installation is required.

## Get started

```sh
./build.sh linux bh
./bh --help
./bh auth status
./bh pr list -R cli/cli --json number,title
./bh api repos/cli/cli --jq .full_name
```

Build with Blood 0.0.22, clang, lld, cmake, ninja and g++. Set `GH_TOKEN` or `GITHUB_TOKEN` in your environment. [Authentication and configuration](docs/coverage.md) explains how existing logins work.

**This client can write to GitHub.** Use `bh` explicitly while migrating scripts. Unsupported forms exit with an error. bh never launches another client, even if `BLOOD_GH_ORIGINAL` is set.

[Commands and limits](docs/guide.md) · [Updating the built-in TLS library](docs/library.md)

## Benchmarks

We compared `bh` with GitHub CLI 2.108.0 on a local TLS server. For each task we checked the output and exit status before measuring. [Results, method and earlier comparisons](docs/numbers.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">
  <img src="docs/numbers-light.svg" alt="View a pull request: bh 3.0 ms, gh 50 ms. Read one repository: bh 3.4 ms, curl 28 ms, gh 54 ms. Filter 1,000 pull requests: bh 27 ms, curl+jq 167 ms, gh 301 ms. Read a setting: bh 0.5 ms, gh 30 ms. One repo, --jq (25 ms RTT): bh 76 ms, curl+jq 87 ms, gh 119 ms. Binary size on disk: curl+jq 0.3 MB, bh 6.3 MB, gh 42 MB." width="760">
</picture>

On build `00662bb`, bh was faster than gh on all 46 timed cases across two workloads. On the four-core VM, gh took 14.8 times as long on average without added latency and 1.65 times as long with a 25 ms round trip. Both figures are geometric means. The static bh binary was 6.31 MB, compared with 41.72 MB for gh. The curl and jq executables together were smaller, excluding their shared libraries.

The benchmark also caught a missing set of defaults in `bh config list`. The [follow-up](docs/numbers.md#configuration-recheck) covers that fix separately. Compatibility is still incomplete. In a separate 400-case comparison, 353 cases matched gh exactly. None launched gh.

## License

[MIT](LICENSE). bh was written with the source of gh and others open; [ORIGINS.md](ORIGINS.md) says what was read, [THIRD-PARTY.md](THIRD-PARTY.md) has their licenses. It is not made or endorsed by GitHub.

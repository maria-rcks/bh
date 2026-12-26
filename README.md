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

## Earlier read benchmarks

These measurements predate standalone mode. They cover the earlier read implementation and its fallback behavior. [Workloads and results](docs/numbers.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">
  <img src="docs/numbers-light.svg" alt="View a pull request: bh 2.5 ms, gitar 4.1 ms, gh-rs 6.5 ms, cha 18 ms, gcli 19 ms, hub 29 ms, gh 39 ms, octo 71 ms. Read one repository: bh 2.9 ms, curl 22 ms, gh-rs 31 ms, xh 32 ms, hub 34 ms, restish 35 ms, gh 48 ms. Filter 1,000 pull requests: bh 24 ms, hub 116 ms, curl 119 ms, xh 135 ms, gh 265 ms, gh-rs 281 ms, restish 462 ms. Read a diff: bh 3.6 ms, curl 25 ms, gh-rs 30 ms, gh 54 ms, cha 63 ms. Read a setting: bh 0.6 ms, gh 29 ms." width="760">
</picture>

## License

[MIT](LICENSE). bh was written with the source of gh and others open; [ORIGINS.md](ORIGINS.md) says what was read, [THIRD-PARTY.md](THIRD-PARTY.md) has their licenses. It is not made or endorsed by GitHub.

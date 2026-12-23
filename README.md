<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="bh" height="56">
</picture>

The reading half of the [GitHub CLI](https://github.com/cli/cli), written in [Blood](https://blood-lang.org). It answers the reads that coding agents make most, with the same output as `gh`, and hands every other call to the original.

## How much faster

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">
  <img src="docs/numbers-light.svg" alt="View a pull request: gitar 4.0 ms, bh 5.4 ms, gh-rs 6.7 ms, gcli 19.9 ms, cha 20 ms, hub 30 ms, gh 39 ms, octo 79 ms. Read one repository: bh 5.4 ms, curl 24 ms, gh-rs 29 ms, xh 30 ms, hub 32 ms, restish 33 ms, gh 45 ms. Filter 1,000 pull requests: bh 22 ms, curl 116 ms, hub 118 ms, xh 142 ms, gh 262 ms, gh-rs 263 ms, restish 468 ms. Read a diff: bh 5.1 ms, curl 20 ms, gh-rs 27 ms, gh 42 ms, cha 56 ms." width="760">
</picture>

Fastest in 28 of 44 tests, tied in 12, behind in 4. `gitar` views a nearby pull request sooner, but prints less of it. GitHub itself adds 300 to 450 ms to each request, whoever asks.

[All tests](docs/numbers.md)

## Build

```sh
./build.sh linux gh        # needs Blood 0.0.19, clang, lld, cmake, ninja, g++ and musl-tools
export PATH=$PWD:$PATH     # ahead of the original, which has to stay installed
gh pr view 1 -R cli/cli --json title,state
```

It uses gh's own login and settings. A token that gh keeps in the system's keychain isn't read, so those calls run the original. The original is looked for in `/usr/bin`, `/opt/homebrew/bin` and `/usr/local/bin`, or at `BLOOD_GH_ORIGINAL`. `BLOOD_TOOLS_OFF=1` sends every call there. macOS builds with `./build.sh mac-ir` and `mac-link`, but has not been run.

The result is one static file. [AWS-LC](https://github.com/aws/aws-lc) 5.19.0 does TLS, built from Amazon's release; the system's certificates decide whom to trust. `gh --version --built-with` prints the version inside, and [docs/library.md](docs/library.md) says how a security fix gets there.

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

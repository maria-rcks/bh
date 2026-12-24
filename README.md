<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="bh" height="56">
</picture>

The reading half of the [GitHub CLI](https://github.com/cli/cli), written in [Blood](https://blood-lang.org). It answers the reads that coding agents make most, with the same output as `gh`, and hands every other call to the original.

## How much faster

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">
  <img src="docs/numbers-light.svg" alt="View a pull request: bh 1.8 ms, gitar 3.5 ms, gh-rs 5.0 ms, gcli 17 ms, cha 18 ms, hub 26 ms, gh 35 ms, octo 65 ms. Read one repository: bh 1.9 ms, curl 19 ms, hub 26 ms, gh-rs 27 ms, xh 27 ms, restish 28 ms, gh 37 ms. Filter 1,000 pull requests: bh 19 ms, curl 96 ms, hub 105 ms, xh 122 ms, gh 240 ms, gh-rs 251 ms, restish 441 ms. Read a diff: bh 2.0 ms, curl 19 ms, gh-rs 25 ms, gh 36 ms, cha 52 ms. Pass a call on to gh: gh 23 ms, bh 24 ms." width="760">
</picture>

Fastest in 31 of 44 tests, tied in 11, behind in 2. The two behind are calls that bh only passes on to gh. GitHub itself adds 300 to 450 ms to each request, whoever asks.

[All tests](docs/numbers.md)

## Build

```sh
./build.sh linux gh        # needs Blood 0.0.20, clang, lld, cmake, ninja and g++
export PATH=$PWD:$PATH     # ahead of the original, which has to stay installed
gh pr view 1 -R cli/cli --json title,state
```

It uses gh's own login and settings. On a Linux desktop `gh auth login` puts the token into the keyring, so bh reads it there, unless the keyring is locked; [docs/coverage.md](docs/coverage.md#the-keyring) says how. On macOS it asks the keychain the way gh does. The original is looked for in `/usr/bin`, `/opt/homebrew/bin` and `/usr/local/bin`, or at `BLOOD_GH_ORIGINAL`. `BLOOD_TOOLS_OFF=1` sends every call there. Where no original is installed, bh answers what it can and [says what it can't](docs/coverage.md#without-the-original). macOS builds with `./build.sh mac-ir` and `mac-link`, both on a Mac. It was tried on Apple silicon with macOS 27.2.

The result is one static file. [AWS-LC](https://github.com/aws/aws-lc) 5.19.0 does TLS, built from Amazon's release; the system's certificates decide whom to trust. `gh --version --built-with` prints the version inside, and [docs/library.md](docs/library.md) says how a security fix gets there.

## What it answers

- `gh api` for reading, also as `-X GET` with fields, with `--jq`, `--paginate`, `--slurp`, `--silent` and `-H "Accept: ..."`
- `gh api graphql` with documents that only hold queries
- `gh pr view`, `gh issue view`, `gh run view` and `gh run list` with `--json` and `--jq`
- `gh pr list`, `gh issue list`, `gh search issues` and `gh search prs`, as text or with `--json`
- `gh release list` and `gh release view`
- `gh pr checks`, `gh pr diff`, `gh issue view --comments`, and `gh run view` with `--log` or `--log-failed`

The repository is named by `-R` or a link, or is the checkout's, when git's and ssh's settings leave no doubt which one gh would take. All of this when the output is not a terminal, and when the original is gh 2.102.0, 2.103.3 or 2.108.0. Those are the versions it was compared with.

Everything else becomes the original before anything is printed: whatever could change something on GitHub, other commands and flags, other versions, other hosts, proxies and unusual settings. [docs/coverage.md](docs/coverage.md) has the details, and where your token goes.

## GitHub's limits

An account may make 5,000 REST requests an hour and spend 5,000 points on GraphQL. bh never uses more of either than gh does for the same call, also when the call fails:

| | bh | gh |
|---|---|---|
| `pr checks` | 1 point | 2 points |
| `pr diff` | 1 request | 1 request, 1 point |
| `search issues`, `search prs` | 1 request | 1 request, 1 point |
| `run list` without the workflow's name | 1 request | 2 requests or more |
| the others | the same as gh, or less | |

One exception: `pr diff` for a pull request that doesn't exist costs one request more. The tests count every call and accept no other.

## Tests

`test/all.sh` fetches the three versions of gh and compares both programs on made-up data: output, errors and exit codes, what each call costs of GitHub's limits, `--jq` against gh's own on 200,000 random filters, certificates, broken replies. It needs no login and no root.

## License

[MIT](LICENSE). bh was written with the source of gh and others open; [ORIGINS.md](ORIGINS.md) says what was read, [THIRD-PARTY.md](THIRD-PARTY.md) has their licenses. It is not made or endorsed by GitHub.

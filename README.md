<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="bh" height="56">
</picture>

The reading half of the [GitHub CLI](https://github.com/cli/cli), written in [Blood](https://blood-lang.org). It answers the reads that coding agents make most, with the same output as `gh`, and hands every other call to the original.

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

Everything else becomes the original before anything is printed: whatever could change something on GitHub, other commands and flags, other versions, other hosts, proxies, unusual settings, and any error that gh would explain better. [docs/coverage.md](docs/coverage.md) has the details, and where your token goes.

## Tests

`test/all.sh` fetches the three versions of gh and compares both programs on made-up data: output, errors and exit codes, `--jq` against gh's own on 200,000 random filters, certificates, broken replies. It needs no login and no root.

## License

[MIT](LICENSE). bh was written with the source of gh and others open; [ORIGINS.md](ORIGINS.md) says what was read, [THIRD-PARTY.md](THIRD-PARTY.md) has their licenses. It is not made or endorsed by GitHub.

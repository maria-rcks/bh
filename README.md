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

## Numbers

| | bh | gh | curl and jq |
|---|---|---|---|
| api, one repository, --jq | 4.5 ms, 9 MB | 37.8 ms, 45 MB | 19.5 ms, 14 MB |
| api, 100 pull requests | 5.7 ms, 12 MB | 44.1 ms, 45 MB | 18.6 ms, 14 MB |
| api, 100 pull requests, --jq | 9.1 ms, 13 MB | 55.2 ms, 48 MB | 28.7 ms, 14 MB |
| api, 1000 pull requests | 18.6 ms, 35 MB | 116 ms, 45 MB | 25.4 ms, 14 MB |
| api, 1000 pull requests, --jq | 51.5 ms, 50 MB | 225 ms, 91 MB | 133 ms, 52 MB |
| api --paginate, 10 pages | 15.2 ms, 11 MB | 96.0 ms, 49 MB |  |
| pr view, title and state | 4.2 ms, 10 MB | 34.3 ms, 45 MB |  |
| pr view, 250 comments | 8.3 ms, 12 MB | 45.1 ms, 47 MB |  |
| pr checks | 4.4 ms, 10 MB | 35.6 ms, 45 MB |  |
| pr diff, 300 KB | 4.5 ms, 10 MB | 35.2 ms, 45 MB |  |
| handed over to gh | 21.5 ms, 40 MB | 21.2 ms, 40 MB |  |
| api, 100 pull requests, --jq, 25 ms away | 79.9 ms, 13 MB | 129 ms, 49 MB | 92.2 ms, 14 MB |
| api --paginate, 10 pages, 25 ms away | 305 ms, 11 MB | 389 ms, 49 MB |  |
| pr view, title and state, 25 ms away | 76.4 ms, 10 MB | 113 ms, 45 MB |  |
| pr view, 250 comments, 25 ms away | 132 ms, 12 MB | 201 ms, 47 MB |  |
| pr checks, 25 ms away | 76.2 ms, 10 MB | 138 ms, 45 MB |  |
| pr diff, 300 KB, 25 ms away | 101 ms, 10 MB | 164 ms, 45 MB |  |

Median of calls made in turn on the test machine, 16 threads of an AMD EPYC (family 26, model 2), on 23 December 2026. The server is a stand-in on the same machine that speaks real TLS and sends compressed replies shaped like GitHub's from memory. For the last rows it is put 25 ms away. GitHub itself takes another 300 to 450 ms for each request, whoever asks. Memory is the peak. bh loses in memory to curl on the large replies, since it checks a whole reply before it prints any of it, and handing over costs a fraction of a millisecond. `curl` is 8.5.0, `jq` 1.7. [bench/results](bench/results) has every run, `bench/run.sh` measures again.

## Tests

`test/all.sh` fetches the three versions of gh and compares both programs on made-up data: output, errors and exit codes, `--jq` against gh's own on 200,000 random filters, certificates, broken replies. It needs no login and no root.

## License

[MIT](LICENSE). bh was written with the source of gh and others open; [ORIGINS.md](ORIGINS.md) says what was read, [THIRD-PARTY.md](THIRD-PARTY.md) has their licenses. It is not made or endorsed by GitHub.

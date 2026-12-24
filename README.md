<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="bh" height="56">
</picture>

The reading half of the [GitHub CLI](https://github.com/cli/cli), written in [Blood](https://blood-lang.org): the reads that coding agents make most, with the same output as `gh`. Every other call goes to the original.

It uses gh's own login. [Where your token goes](docs/coverage.md)

## How much faster

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">
  <img src="docs/numbers-light.svg" alt="View a pull request: bh 1.8 ms, gitar 3.5 ms, gh-rs 5.0 ms, gcli 17 ms, cha 18 ms, hub 26 ms, gh 35 ms, octo 65 ms. Read one repository: bh 1.9 ms, curl 19 ms, hub 26 ms, gh-rs 27 ms, xh 27 ms, restish 28 ms, gh 37 ms. Filter 1,000 pull requests: bh 19 ms, curl 96 ms, hub 105 ms, xh 122 ms, gh 240 ms, gh-rs 251 ms, restish 441 ms. Read a diff: bh 2.0 ms, curl 19 ms, gh-rs 25 ms, gh 36 ms, cha 52 ms. Pass a call on to gh: gh 23 ms, bh 24 ms." width="760">
</picture>

Fastest in 31 of 44 tests, tied in 11, behind in 2. bh only passes those two on to gh, and GitHub itself adds 300 to 450 ms to each request, whoever asks. [All numbers](docs/numbers.md)

## Build

```sh
./build.sh linux gh        # needs Blood 0.0.22, clang, lld, cmake, ninja and g++
export PATH=$PWD:$PATH     # ahead of the original, which has to stay installed
```

TLS is built in, so [a security fix there needs a new build](docs/library.md).

[In detail](docs/guide.md)

## License

[MIT](LICENSE). bh was written with the source of gh and others open; [ORIGINS.md](ORIGINS.md) says what was read, [THIRD-PARTY.md](THIRD-PARTY.md) has their licenses. It is not made or endorsed by GitHub.

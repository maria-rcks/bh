<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="bh" height="56">
</picture>

The reading half of the [GitHub CLI](https://github.com/cli/cli), written in [Blood](https://blood-lang.org): the reads that coding agents make most, with the same output as `gh`. Every other call goes to the original.

It uses gh's own login. [Where your token goes](docs/coverage.md)

## How much faster

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">
  <img src="docs/numbers-light.svg" alt="View a pull request: bh 2.5 ms, gitar 4.1 ms, gh-rs 6.5 ms, cha 18 ms, gcli 19 ms, hub 29 ms, gh 39 ms, octo 71 ms. Read one repository: bh 2.9 ms, curl 22 ms, gh-rs 31 ms, xh 32 ms, hub 34 ms, restish 35 ms, gh 48 ms. Filter 1,000 pull requests: bh 24 ms, hub 116 ms, curl 119 ms, xh 135 ms, gh 265 ms, gh-rs 281 ms, restish 462 ms. Read a diff: bh 3.6 ms, curl 25 ms, gh-rs 30 ms, gh 54 ms, cha 63 ms. Read a setting: bh 0.6 ms, gh 29 ms." width="760">
</picture>

Fastest in 37 of 46 tests, tied in 7, behind in 2. The two behind are a call that bh only passes on to gh. GitHub itself adds 300 to 450 ms to each request, whoever asks. [All numbers](docs/numbers.md)

## Build

```sh
./build.sh linux gh        # needs Blood 0.0.22, clang, lld, cmake, ninja and g++
export PATH=$PWD:$PATH     # ahead of the original, which has to stay installed
```

TLS is built in, so [a security fix there needs a new build](docs/library.md).

[In detail](docs/guide.md)

## License

[MIT](LICENSE). bh was written with the source of gh and others open; [ORIGINS.md](ORIGINS.md) says what was read, [THIRD-PARTY.md](THIRD-PARTY.md) has their licenses. It is not made or endorsed by GitHub.

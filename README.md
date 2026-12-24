<picture>
  <source media="(prefers-color-scheme: dark)" srcset="logo/wordmark-dark.svg">
  <img src="logo/wordmark-light.svg" alt="bh" height="56">
</picture>

The reading half of the [GitHub CLI](https://github.com/cli/cli), written in [Blood](https://blood-lang.org): the reads that coding agents make most, with the same output as `gh`. Every other call goes to the original.

It uses gh's own login. [Where your token goes](docs/coverage.md)

## How much faster

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">
  <img src="docs/numbers-light.svg" alt="View a pull request: bh 3.5 ms, gitar 4.7 ms, gh-rs 7.8 ms, gcli 26 ms, cha 27 ms, hub 36 ms, gh 56 ms, octo 107 ms. Read one repository: bh 3.1 ms, curl 24 ms, gh-rs 33 ms, hub 35 ms, restish 37 ms, xh 37 ms, gh 50 ms. Filter 1,000 pull requests: bh 25 ms, curl 138 ms, hub 149 ms, xh 161 ms, gh-rs 312 ms, gh 335 ms, restish 578 ms. Read a diff: bh 3.9 ms, curl 28 ms, gh-rs 36 ms, gh 59 ms, cha 64 ms. Read a setting: bh 0.9 ms, gh 37 ms." width="760">
</picture>

Fastest in 39 of 44 tests, tied in 5, behind in 0. GitHub itself adds 300 to 450 ms to each request, whoever asks. [All numbers](docs/numbers.md)

## Build

```sh
./build.sh linux gh        # needs Blood 0.0.22, clang, lld, cmake, ninja and g++
export PATH=$PWD:$PATH     # ahead of the original, which has to stay installed
```

TLS is built in, so [a security fix there needs a new build](docs/library.md).

[In detail](docs/guide.md)

## License

[MIT](LICENSE). bh was written with the source of gh and others open; [ORIGINS.md](ORIGINS.md) says what was read, [THIRD-PARTY.md](THIRD-PARTY.md) has their licenses. It is not made or endorsed by GitHub.

# Authentication and configuration

bh uses the GitHub API directly. The command parser reports unsupported input locally. It never checks an installed GitHub CLI version, runs a fallback program or consults the old version cache. `BLOOD_TOOLS_OFF=1` disables configured calls.

## Settings

Set `GH_TOKEN` or `GITHUB_TOKEN` for github.com. The first nonempty value wins. Without either variable, bh can read a compatible github.com entry in `hosts.yml`. An expiring login that needs a refresh requires an environment token. Run `bh auth status` to check the current account through `GET /user`. The command neither prints nor stores the token.

Settings live under `GH_CONFIG_DIR`, then `$XDG_CONFIG_HOME/gh`, then `$HOME/.config/gh`. A fresh installation needs no configuration files. `config get git_protocol` defaults to `https` and `config get prompt` defaults to `enabled`. Enterprise hosts, alternate API hosts and proxy settings are unsupported.

`bh config list` shows the 16 public settings in GitHub CLI 2.108.0 order. It leaves out arbitrary top-level entries and nested keys. A value set to an empty string overrides its default. For an empty value, `bh config get KEY` succeeds without printing a newline. Listing a setting does not imply that bh implements every feature of gh.

## The keyring

On Linux, an existing user entry with no plaintext token can use the running Secret Service over the session bus. bh does not unlock it or start a new service. On macOS use an environment token.

## Where the token goes

Normal requests use HTTPS to `api.github.com` on port 443 and verify the server certificate against the system trust store. The configured token is omitted after a redirect leaves the API host. bh refuses to replay an API write on redirect. A configured `http_unix_socket` sends requests directly to that socket, including authorization. Only use a trusted socket.

See [TLS updates](library.md) and the [command guide](guide.md).

## What gh asks for and bh doesn't

gh makes some requests whose answers don't show. bh leaves them out, so if only such a request fails, gh ends with an error and bh answers:

- which kinds of search GitHub has, before `search issues` and `search prs`
- the names of the workflows, for `run list` without `workflowName`
- an issue's projects, for `issue view --comments`
- whether GitHub knows immutable releases, before `release list`
- a draft with the same tag, for `release view` of one that is published

## Logs

gh keeps the logs of a finished run in its cache, `~/.cache/gh/run-log-<run>-<time>.zip`, so that looking twice asks once. bh reads and writes the same file, with the same content, readable for its owner only. It gets its name when it is complete, so neither a second call nor a kill leaves half of one. (On a disk that can't make a file without a name, a kill can leave a `.part` beside it, which the next call takes over.) A log can hold secrets; bh puts it on standard output and into that file, nowhere else. A log is unpacked and printed in pieces of 64 KB, so the size of a run doesn't matter, nor what a zip file claims about itself: 40 jobs of 6 MB take 11 MB of memory. Ambiguous or unsupported archives fail locally.

## Memory

A reply is held whole, up to 256 MB, but printed in pieces, and pages are printed as they come. When there is no memory left, bh says `gh: out of memory` and ends with 1.

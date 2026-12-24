# What bh answers and what it leaves to gh

A call is either answered whole or handed over whole, before anything is printed. Handing over replaces the process, so exit codes, prompts and signals are the original's.

## What runs the original

- Any version of gh that wasn't compared (`src/version.blood`). The original is asked for its version once. The answer is kept in `~/.cache/blood-gh/original` with the file's size, times and inode, so an update is noticed. An original that is a script is never trusted.
- Anything that can change GitHub, and `gh api` with `--input`, or with fields or `-X` for anything but GET and `graphql`.
- A GraphQL document with a mutation, a subscription or a definition, or one that `src/query.blood` can't read to its end. Fields with `[`, `@file` or `{owner}`, and `--paginate` on GraphQL.
- A terminal on standard output, `BLOOD_TOOLS_OFF=1`, a proxy, `GH_DEBUG`, `GH_REPO`, a `GH_HOST` other than github.com, a custom certificate file.
- A token in the keychain of macOS, or in a Linux keyring that is locked, slow or missing ([below](#the-keyring)). A token that expires, which gh can renew.
- A `config.yml` or `hosts.yml` with more than plain nested values, bare or in quotes (`src/conf.blood`).
- No `-R` in a checkout where anything could change what its remotes mean (`src/checkout.blood`): `insteadOf`, `include`, `GIT_*` variables, a `Match` or an unclear `HostName` for ssh, another GitHub in `hosts.yml`, `GH_REPO`, a folder that belongs to somebody else. bh reads the same files as `git remote -v` and `ssh -G`, prefers the remote that `gh repo set-default` marked, then `upstream`, `github`, `origin`, and starts no other program.
- No number or link for `pr` and `issue`: gh looks for the branch's pull request.
- `--template`, the plain text of `pr view`, `issue view`, `run view` and `run list`, `--attempt`, and jq features outside `src/jq_parse.blood`.
- A `--jq` filter that some reply could lead outside of what is covered. That is decided before asking (`src/jq_sure.blood`).
- A connection that can't be made, or that breaks.

Two differences are on purpose. bh doesn't send gh's usage telemetry. And once a redirect has left `api.github.com`, it doesn't attach the token again; gh does when a later one leads back.

## Settings

`gh config get KEY` is answered from `config.yml`, for a setting that is written there with a plain value, and for `git_protocol` and `prompt` also when they aren't. With `--host`, for a setting without a value, or for one that gh doesn't know, the original answers. bh changes no setting.

## Without the original

Where none of the usual places has another gh and `BLOOD_GH_ORIGINAL` isn't set, bh stands in for gh 2.108.0. Everything under "What it answers" in the README works the same, and these print text there too, as gh does into a pipe (`src/plain.blood`, `src/status.blood`):

- `gh pr view` and `gh issue view`, also with `--comments`
- `gh repo view`, also with `--json` for the simple fields
- `gh run view`, with `--job`, `--verbose` and `--exit-status`
- `gh pr status`, also with `--conflict-status` and `--json`

They don't ask GitHub for what they don't show, so where gh fails because it is refused some of that, bh answers. The rest ends with a sentence and exit status 1, or gh's 4 where there is no login, and nothing is sent to GitHub for it. Three things are different then:

- Settings may be missing. `GH_TOKEN` is enough for a login.
- On a terminal bh prints what it prints into a pipe: no colours, no pager.
- `gh --version` says `gh version 2.108.0 (bh)`.

A connection that can't be made ends with gh's words for that. gh itself would name the certificate or the reply that was wrong; bh doesn't.

## What a call costs

Handing over after GitHub has answered would make the original ask again, and both requests would count against the account's hourly limits. So once there is a reply, bh ends the call itself, with gh's output, words and exit status: a filter that fails, a pull request that doesn't exist, a missing scope, an exhausted limit, a reply that isn't JSON (`src/trouble.blood`). `test/compare.py` counts the REST requests and GraphQL points of every call and fails when one costs more than gh's.

There is one exception that it allows. `gh pr diff` looks the number up with GraphQL and then fetches the diff by REST; bh only does the second. For a number that doesn't exist, the original then runs too, so that call costs one REST request more. Outside of the test, a connection that breaks in the middle of a reply also makes the original ask again, and so would a reply that GitHub doesn't send: a redirect to an address with a port, or a number in a text of more than 18 digits that a filter turns into a number.

Four replies that GitHub doesn't send still make the original ask again, with the same output in the end: a number beyond a `float64` under `--jq`, more than ten redirects or one to `?...` alone, and a redirect to an address that names no scheme or another one than https.

## What gh asks for and bh doesn't

gh makes some requests whose answers don't show. bh leaves them out, so if only such a request fails, gh ends with an error and bh answers:

- which kinds of search GitHub has, before `search issues` and `search prs`
- the names of the workflows, for `run list` without `workflowName`
- an issue's projects, for `issue view --comments`
- whether GitHub knows immutable releases, before `release list`
- a draft with the same tag, for `release view` of one that is published

## Logs

gh keeps the logs of a finished run in its cache, `~/.cache/gh/run-log-<run>-<time>.zip`, so that looking twice asks once. bh reads and writes the same file, with the same content, readable for its owner only. It gets its name when it is complete, so neither a second call nor a kill leaves half of one. (On a disk that can't make a file without a name, a kill can leave a `.part` beside it, which the next call takes over.) A log can hold secrets; bh puts it on standard output and into that file, nowhere else. A log is unpacked and printed in pieces of 64 KB, so the size of a run doesn't matter, nor what a zip file claims about itself: 40 jobs of 6 MB take 11 MB of memory. All of it is looked at once before the first byte is printed, because after that the original couldn't take over. A zip file that Go's reader takes in more than one way, or not at all, is the original's. So is a job that isn't in the file and has more than 16 MB. `test/logs.py` and `test/zips.py` check all of this.

## The keyring

`gh auth login` gives the token to the desktop's keyring when there is one, and writes it to `hosts.yml` only when there is none. So on most Linux desktops the keyring is the only place that has it. bh looks there when neither the environment nor `hosts.yml` has a token, and only for a call that it answers itself (`src/keyring.blood`):

- It asks the same service as gh, `org.freedesktop.secrets` on the user's session bus, for the same entry.
- It only reads. It asks whether the keyring and the entry are locked and never unlocks them, and it doesn't start a keyring that isn't running, so it never opens a window.
- Locked, missing, unclear, or not done within a quarter of a second of waiting for it: the original gets the call. Whether the keyring is open is settled before bh connects to GitHub, whether the entry is, right after. Nothing is asked of GitHub before the token is there.
- Only the program that owns the service's name on the bus is listened to, and only a bus that runs as the same user or as root.
- The token stays in memory. From then on the process leaves no core file when it crashes, and the user's other programs can't look into it.

Tried with GNOME's keyring 46, KDE's wallet of Frameworks 5.115 and 6.13, and KeePassXC 2.7.6. KeePassXC asks the user about every program that wants an entry, so its calls go to gh, unless that question is switched off. `test/keyring.py` has a made-up keyring that is locked, slow, broken or hostile.

## Memory

A reply is held whole, up to 256 MB, but printed in pieces, and pages are printed as they come. When there is no memory left, bh says `gh: out of memory` and ends with 1.

## Where the token goes

To `api.github.com` on port 443 and nowhere else. Every address that comes from a reply, in a redirect or a `Link`, is read whole by `src/place.blood`. A port, a user, an escape or capitals in it send the call to the original.

TLS is AWS-LC, which is inside the program, with the system's trusted roots; [library.md](library.md) says what it checks. When a certificate is refused, the original gets the call and says why. `src/secure.blood` is the only file that knows sockets and TLS, `src/net.blood` speaks HTTP over it.

## Versions

`Setup.newer` in `src/version.blood` turns on what 2.108.0 does differently: gojq 0.12.20's rules, a wider look for escape sequences, and a hint for agents after reading an open pull request. The hint needs to know whether the account has event subscriptions, which is asked once a day.

## Why it is faster

It starts in a few milliseconds, reads a reply without building types for it, and asks less: `pr checks` is one query instead of four requests, `pr diff` one request instead of two, `pr list --search` one instead of two.

## Building

Always use `build.sh`. A plain `blood build` gives a file that needs glibc 2.36, so it wouldn't start on Ubuntu 22.04 and couldn't hand over either. This one needs 2.34.

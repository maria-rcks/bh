# Making it faster

Start: 4.5 ms for one small `gh api` call over TLS where gh 2.108.0 takes 38 and curl with jq 20, 9 MB of peak memory where gh takes 45 and curl 14, on 16 threads of an AMD EPYC (family 26, model 2). Two runs of the same build differ by up to 17% on calls under 10 ms, 10% above, and 1% on the rows that are 25 ms away.

The goal is every row won against every other client, not only against gh.

Rules: one change at a time, old and new measured in turn by `bench/run.sh --more old=PROGRAM`. A change stays when its row wins by more than the noise, no other row loses by more, and `test/all.sh` passes. Checks of certificates, addresses and versions are not up for trade.

## Kept

- A whole reply is printed from where it was read. 1,000 pull requests (12 MB): 19.2 to 15.7 ms, 34.8 to 23.4 MB.
- Only what a filter looks at is built, the rest of the reply is checked and passed over (`src/jq_need.blood`). 1,000 pull requests with `--jq`: 55.7 to 20.0 ms, 50.6 to 23.7 MB. 100: 9.2 to 6.4 ms, 13.7 to 11.0 MB. A filter that fails runs again on the whole reply, since its error shows the value it met.
- A JSON reply over 1 MB is unpacked, cleaned and printed piece by piece once all of it has arrived. 12 MB: 23.5 to 13.0 MB of memory, 17.2 to 16.0 ms.

- `--version` is answered from what the original said when it was asked for it: 50 to 2 ms.
- A few well-known roots are looked for before the folder's 250 names are read. 8.8 to 8.2 ms once and level once, so within the noise; kept because it does less.

- AWS-LC inside a static file with musl, in place of the system's OpenSSL opened at run time ([library.md](library.md)). `pr view`: 4.9 to 2.0 ms and 9.6 to 4.2 MB. No nearby row under 10 ms lost, most take half the time, and every row takes 4 to 6 MB less. Handing a call over: 0.69 to 0.46 ms, 0.25 of them starting any program.

- The first TLS message is made while the connection is still being opened, and only IPv4 addresses are looked up. `pr view`: 1.98 to 1.93 ms, 1.34 to 1.30 of the processor.
- Relocations in the packed form: 1.94 to 1.89 ms, the file is 0.13 MB smaller.

- A call that is handed over starts the original without Blood's arena, which reserved 16 GB of addresses first: 0.42 to 0.39 ms, 0.23 of them starting any program.

- `gh config get` is answered here: 80 ms before, since it was handed over, and 1.9 after, on a slower machine (Xeon Gold 6312U). It reads the same two files as every other call and asks nobody. This is the call that the row "handed over to gh" has always measured, so that row no longer shows what handing over costs. That is still there: 0.52 ms on that machine, measured with an original that ends at once.
- The receive window is open from the start instead of growing with what was read. With ordinary packets of 1,500 bytes and 25 ms: 1,000 pull requests (640 KB compressed) 277 to 252 ms, 4,000 of them 411 to 372. Replies of 100 KB and less gain nothing there. In the rows below they do gain a round trip, because packets on one machine are 64 KB large.

## Tried and undone

- blibc in place of musl: 1.45 against 1.46 ms, level, and the file is 0.1 MB larger.
- OpenSSL without its error texts and name tables: OpenSSL 3 refuses to start with those options.
- OpenSSL opened on a thread of its own beside the name lookup: 9.3 against 8.2 ms, and a third more processor time.
- With OpenSSL, before AWS-LC: one piece by link-time optimisation, without the crash reporter and with or without the block cache: a call handed over costs 1.1 ms in every build, and no other row moved. What takes the time is the dynamic C library, which bh needs to look up names and to open OpenSSL.

## Behind

- Calls that are really handed over, by the 0.16 ms of looking first.
- Tied are the calls 25 and 60 ms away: three round trips take 75 and 180 ms, and the best other client is within 10% of that.

## Limits

- Every handed-over call pays 0.16 ms for looking first.
- The certificate step on GitHub's own chain takes 0.29 ms: 0.05 to read and parse the root, 0.21 for the signatures (one P-256, the others P-384). With the test chain it is 0.09, 0.04 of them the root.
- Pages come one after another. Asking for the next one before the last is through would cost a request that gh doesn't make whenever a filter fails in between, and several at once is against what GitHub asks for.

- Three round trips: connect, TLS 1.3, the request. GitHub refuses TCP Fast Open and TLS early data, and a resumed session saves no round trip.
- A connection that a background process keeps open would save two of them, but holds the token in memory between calls.

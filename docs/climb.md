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

## Tried and undone

- OpenSSL without its error texts and name tables: OpenSSL 3 refuses to start with those options.
- OpenSSL opened on a thread of its own beside the name lookup: 9.3 against 8.2 ms, and a third more processor time.
- One piece by link-time optimisation, without the crash reporter and with or without the block cache: a call handed over costs 1.1 ms in every build, and no other row moved. What takes the time is the dynamic C library, which bh needs to look up names and to open OpenSSL.

## Behind

- `pr view` nearby, 5.4 ms against gitar's 4.0. OpenSSL takes 0.4 ms to load and 1.1 to fill its tables of algorithms, which nothing outside of it can skip. A TLS library of our own would save that; it isn't worth it for a program that holds a login, and at 25 ms the two are level.
- Handed-over calls, by the 1.1 ms of the start.

## Limits

- Every handed-over call pays 1.1 ms for looking first.
- A small call is 4 to 7 ms, 2 of them loading OpenSSL and `SSL_CTX_new`, 30% of it OpenSSL building its algorithm tables and 30% the kernel mapping it; bh's own code is 3%. The tables are built while the connection is on its way, so at 25 ms the call takes 75.2 where the three round trips alone take 75.
- A larger receive buffer saves a round trip for 300 KB here, but only because the stand-in on the same machine has no slow start worth the name.

- Pages come one after another. Asking for the next one before the last is through would cost a request that gh doesn't make whenever a filter fails in between, and several at once is against what GitHub asks for.

- Three round trips: connect, TLS 1.3, the request. GitHub refuses TCP Fast Open and TLS early data, and a resumed session saves no round trip.
- A connection that a background process keeps open would save two of them, but holds the token in memory between calls.

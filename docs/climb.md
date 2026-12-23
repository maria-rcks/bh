# Making it faster

Start: 4.5 ms for one small `gh api` call over TLS where gh 2.108.0 takes 38 and curl with jq 20, 9 MB of peak memory where gh takes 45 and curl 14, on 16 threads of an AMD EPYC (family 26, model 2). Two runs of the same build differ by up to 17% on calls under 10 ms, 10% above, and 1% on the rows that are 25 ms away.

Rules: one change at a time, old and new measured in turn by `bench/run.sh --more old=PROGRAM`. A change stays when its row wins by more than the noise, no other row loses by more, and `test/all.sh` passes. Checks of certificates, addresses and versions are not up for trade.

## Kept

- A whole reply is printed from where it was read. 1,000 pull requests (12 MB): 19.2 to 15.7 ms, 34.8 to 23.4 MB.
- Only what a filter looks at is built, the rest of the reply is checked and passed over (`src/jq_need.blood`). 1,000 pull requests with `--jq`: 55.7 to 20.0 ms, 50.6 to 23.7 MB. 100: 9.2 to 6.4 ms, 13.7 to 11.0 MB. A filter that fails runs again on the whole reply, since its error shows the value it met.

## Tried and undone

## Limits

- Pages come one after another. Asking for the next one before the last is through would cost a request that gh doesn't make whenever a filter fails in between, and several at once is against what GitHub asks for.

- Three round trips: connect, TLS 1.3, the request. GitHub refuses TCP Fast Open and TLS early data, and a resumed session saves no round trip.
- A connection that a background process keeps open would save two of them, but holds the token in memory between calls.

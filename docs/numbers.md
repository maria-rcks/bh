# Numbers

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

Median of calls made in turn on the test machine, 16 threads of an AMD EPYC (family 26, model 2), on 23 December 2026. The server is a stand-in on the same machine that speaks real TLS and sends compressed replies shaped like GitHub's from memory. For the last rows it is put 25 ms away. GitHub itself takes another 300 to 450 ms for each request, whoever asks. Memory is the peak. bh loses in memory to curl on the large replies, since it checks a whole reply before it prints any of it, and handing over costs a fraction of a millisecond. `curl` is 8.5.0, `jq` 1.7. [bench/results](../bench/results) has every run, `bench/run.sh` measures again.

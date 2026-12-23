# Numbers

| | bh | first version | gh | curl and jq |
|---|---|---|---|---|
| api, one repository | 5.2 ms, 10 MB | 5.0 ms, 9 MB | 43.9 ms, 45 MB | 21.1 ms, 14 MB |
| api, one repository, --jq | 5.6 ms, 10 MB | 6.2 ms, 10 MB | 52.0 ms, 45 MB | 24.8 ms, 14 MB |
| api, 30 pull requests, --jq | 7.2 ms, 10 MB | 7.7 ms, 11 MB | 60.8 ms, 46 MB | 28.7 ms, 14 MB |
| api, 100 pull requests | 7.9 ms, 11 MB | 7.3 ms, 12 MB | 57.0 ms, 45 MB | 24.1 ms, 14 MB |
| api, 100 pull requests, --jq | 6.1 ms, 11 MB | 9.2 ms, 14 MB | 58.1 ms, 48 MB | 30.1 ms, 14 MB |
| api, 1000 pull requests | 15.4 ms, 13 MB | 21.2 ms, 35 MB | 138 ms, 45 MB | 29.6 ms, 14 MB |
| api, 1000 pull requests, --jq | 21.4 ms, 24 MB | 57.3 ms, 50 MB | 244 ms, 92 MB | 139 ms, 52 MB |
| api --paginate, 10 pages | 11.8 ms, 10 MB | 17.0 ms, 11 MB | 127 ms, 49 MB |  |
| api graphql | 4.6 ms, 10 MB | 4.6 ms, 10 MB | 39.5 ms, 45 MB | 19.2 ms, 14 MB |
| pr view, title and state | 4.7 ms, 10 MB | 4.8 ms, 10 MB | 39.7 ms, 45 MB |  |
| pr view, 250 comments | 9.0 ms, 12 MB | 9.4 ms, 12 MB | 53.6 ms, 47 MB |  |
| pr list | 4.3 ms, 10 MB | 4.6 ms, 10 MB | 37.9 ms, 45 MB |  |
| issue view, with comments | 4.7 ms, 10 MB | 4.8 ms, 10 MB | 38.9 ms, 45 MB |  |
| pr checks | 4.4 ms, 10 MB | 4.6 ms, 10 MB | 39.2 ms, 45 MB |  |
| pr diff, 300 KB | 4.9 ms, 10 MB | 5.0 ms, 10 MB | 41.0 ms, 45 MB |  |
| handed over to gh | 22.4 ms, 40 MB | 22.3 ms, 40 MB | 21.8 ms, 40 MB |  |
| api, one repository, --jq, 25 ms away | 76.2 ms, 10 MB | 76.0 ms, 10 MB | 113 ms, 45 MB | 82.4 ms, 14 MB |
| api, 100 pull requests, --jq, 25 ms away | 79.2 ms, 11 MB | 81.3 ms, 14 MB | 143 ms, 48 MB | 94.8 ms, 14 MB |
| api --paginate, 10 pages, 25 ms away | 304 ms, 10 MB | 309 ms, 11 MB | 421 ms, 49 MB |  |
| pr view, title and state, 25 ms away | 76.5 ms, 10 MB | 77.0 ms, 10 MB | 116 ms, 45 MB |  |
| pr view, 250 comments, 25 ms away | 130 ms, 13 MB | 129 ms, 12 MB | 198 ms, 47 MB |  |
| pr checks, 25 ms away | 76.4 ms, 10 MB | 76.5 ms, 10 MB | 139 ms, 45 MB |  |
| pr diff, 300 KB, 25 ms away | 101 ms, 10 MB | 101 ms, 10 MB | 169 ms, 45 MB |  |

Median of calls made in turn on the test machine, 16 threads of an AMD EPYC (family 26, model 2), on 23 December 2026. The server is a stand-in on the same machine that speaks real TLS and sends compressed replies shaped like GitHub's from memory. For the last rows it is put 25 ms away. GitHub itself takes another 300 to 450 ms for each request, whoever asks. Memory is the peak. The first version is commit cd95fb4, measured in the same run. Handing over costs up to a millisecond and gains nothing. `curl` is 8.5.0, `jq` 1.7. [bench/results](../bench/results) has every run, `bench/run.sh` measures again.

Two runs of the same build differed by up to 54% on calls under 10 ms when the machine was restless, and by 2% or so on the rows that are 25 ms away. So only times from one run are put side by side.

## Other sizes, two processors

The same with other contents and sizes on two processors, which wasn't looked at while making bh faster.

| | bh | first version | gh | curl and jq |
|---|---|---|---|---|
| api, one repository | 4.1 ms, 10 MB | 4.5 ms, 9 MB | 38.2 ms, 45 MB | 19.2 ms, 14 MB |
| api, one repository, --jq | 4.1 ms, 10 MB | 4.4 ms, 10 MB | 39.8 ms, 45 MB | 20.4 ms, 14 MB |
| api, 12 pull requests, --jq | 4.5 ms, 10 MB | 5.4 ms, 10 MB | 44.7 ms, 46 MB | 21.5 ms, 14 MB |
| api, 37 pull requests | 5.0 ms, 10 MB | 5.3 ms, 10 MB | 45.2 ms, 45 MB | 20.3 ms, 14 MB |
| api, 37 pull requests, --jq | 4.7 ms, 10 MB | 7.5 ms, 13 MB | 46.5 ms, 47 MB | 23.6 ms, 14 MB |
| api, 700 pull requests | 12.7 ms, 13 MB | 15.3 ms, 27 MB | 97.3 ms, 45 MB | 24.9 ms, 14 MB |
| api, 700 pull requests, --jq | 15.3 ms, 19 MB | 39.0 ms, 38 MB | 164 ms, 79 MB | 97.7 ms, 37 MB |
| api --paginate, 7 pages | 5.2 ms, 10 MB | 7.2 ms, 10 MB | 51.5 ms, 47 MB |  |
| api graphql | 3.8 ms, 10 MB | 4.2 ms, 10 MB | 38.5 ms, 45 MB | 18.3 ms, 14 MB |
| pr view, title and state | 4.0 ms, 10 MB | 4.4 ms, 10 MB | 38.3 ms, 46 MB |  |
| pr view, 130 comments | 6.0 ms, 11 MB | 6.3 ms, 11 MB | 43.6 ms, 46 MB |  |
| pr list | 3.8 ms, 10 MB | 4.3 ms, 10 MB | 38.9 ms, 46 MB |  |
| issue view, with comments | 3.7 ms, 10 MB | 4.1 ms, 10 MB | 31.8 ms, 45 MB |  |
| pr checks | 3.7 ms, 10 MB | 3.9 ms, 10 MB | 33.2 ms, 46 MB |  |
| pr diff, 500 KB | 4.0 ms, 10 MB | 4.2 ms, 10 MB | 33.7 ms, 46 MB |  |
| handed over to gh | 24.4 ms, 40 MB | 23.4 ms, 40 MB | 23.6 ms, 40 MB |  |
| api, one repository, --jq, 60 ms away | 184 ms, 10 MB | 184 ms, 9 MB | 217 ms, 45 MB | 189 ms, 14 MB |
| api, 37 pull requests, --jq, 60 ms away | 185 ms, 10 MB | 187 ms, 13 MB | 224 ms, 46 MB | 195 ms, 14 MB |
| api --paginate, 7 pages, 60 ms away | 550 ms, 10 MB | 553 ms, 10 MB | 607 ms, 47 MB |  |
| pr view, title and state, 60 ms away | 184 ms, 10 MB | 184 ms, 10 MB | 218 ms, 45 MB |  |
| pr view, 130 comments, 60 ms away | 247 ms, 11 MB | 247 ms, 11 MB | 350 ms, 47 MB |  |
| pr checks, 60 ms away | 184 ms, 10 MB | 184 ms, 10 MB | 279 ms, 46 MB |  |
| pr diff, 500 KB, 60 ms away | 245 ms, 10 MB | 245 ms, 10 MB | 344 ms, 46 MB |  |

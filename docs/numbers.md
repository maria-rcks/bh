# Numbers

Measured with `bench/run.sh --rivals` and `bench/run.sh --rivals --second`, which fetch and build the other clients first (`bench/rivals.sh` says what that needs); `bench/publish.py` writes them here and draws the README's picture. bench/results has the files, also those of the comparison between versions of bh.

<!-- numbers -->
Fastest in 31 of 44 tests, tied in 11, behind in 2. Least memory in 42 of 44 tests, tied in 0, behind in 2.

Behind in time: handed over to gh, 4% behind gh; handed over to gh (second set), 2% behind gh.

Behind in memory: handed over to gh, 1% behind gh; handed over to gh (second set), 1% behind gh.

## What a call asks GitHub for

| | bh | gh | gh-rs | gitar | cha | gcli | hub | octo | curl | xh | restish |
|---|---|---|---|---|---|---|---|---|---|---|---|
| api, one repository | 1 REST | 1 REST | 1 REST |  |  |  | 1 REST |  | 1 REST | 1 REST | 1 REST |
| api, one repository, --jq | 1 REST | 1 REST | 1 REST |  |  |  | 1 REST |  | 1 REST | 1 REST | 1 REST |
| api, 100 pull requests | 1 REST | 1 REST | 1 REST |  |  |  | 1 REST |  | 1 REST | 1 REST | 1 REST |
| api, 100 pull requests, --jq | 1 REST | 1 REST | 1 REST |  |  |  | 1 REST |  | 1 REST | 1 REST | 1 REST |
| api, 1000 pull requests | 1 REST | 1 REST | 1 REST |  |  |  | 1 REST |  | 1 REST | 1 REST | 1 REST |
| api, 1000 pull requests, --jq | 1 REST | 1 REST | 1 REST |  |  |  | 1 REST |  | 1 REST | 1 REST | 1 REST |
| api --paginate, 10 pages, --jq | 10 REST | 10 REST | 10 REST |  |  |  | 10 REST |  |  |  |  |
| pr view, title, state and text | 1 GraphQL | 1 GraphQL | 1 REST | 1 REST | 1 REST | 1 REST | 1 REST | 1 REST |  |  |  |
| pr list, 30 | 1 GraphQL | 1 GraphQL | 1 REST | 1 REST | 1 REST | 1 REST | 1 REST | 1 REST |  |  |  |
| pr diff, 300 KB | 1 REST | 1 REST + 1 GraphQL | 1 REST |  | 1 REST |  |  |  | 1 REST |  |  |
| issue view, with 30 comments | 1 GraphQL | 1 GraphQL |  |  | 2 REST | 2 REST |  |  |  |  |  |
| pr checks | 1 GraphQL | 2 GraphQL |  |  | 3 REST |  |  |  |  |  |  |
| handed over to gh |  |  |  |  |  |  |  |  |  |  |  |

## Size on disk

| program | MB |
|---|---|
| jq | 0.03 |
| curl | 0.30 |
| gcli | 0.45 |
| jaq | 4.41 |
| bh | 5.21 |
| cha | 5.72 |
| hub | 9.81 |
| gitar | 10.64 |
| xh | 11.16 |
| octo | 11.95 |
| gh-rs | 14.02 |
| github-mcp-server | 30.90 |
| restish | 33.54 |
| gh | 41.72 |

## Every row

| | program | ms | processor, ms | memory, MB |
|---|---|---|---|---|
| api, one repository | bh | 1.9 | 1.1 | 3.8 |
|  | curl | 18.8 | 18.5 | 13.5 |
|  | hub | 26.2 | 31.8 | 13.1 |
|  | gh-rs | 27.1 | 26.3 | 9.9 |
|  | xh | 27.2 | 26.6 | 8.4 |
|  | restish | 28.0 | 46.0 | 31.9 |
|  | gh | 37.3 | 57.3 | 44.4 |
| api, one repository, --jq | bh | 2.0 | 1.2 | 4.1 |
|  | curl | 18.9 | 20.3 | 13.5 |
|  | curl and jaq | 19.2 | 20.8 | 13.5 |
|  | gh-rs | 25.6 | 25.1 | 10.3 |
|  | hub and jaq | 25.7 | 32.5 | 13.0 |
|  | restish and jaq | 26.2 | 43.9 | 31.9 |
|  | xh and jaq | 27.6 | 29.1 | 10.2 |
|  | gh | 33.7 | 50.6 | 44.8 |
| api, 100 pull requests | bh | 3.6 | 2.7 | 6.1 |
|  | curl | 19.5 | 19.2 | 13.6 |
|  | hub | 26.8 | 31.3 | 13.1 |
|  | xh | 28.7 | 28.5 | 9.7 |
|  | gh-rs | 34.1 | 33.6 | 17.0 |
|  | gh | 45.4 | 64.9 | 44.4 |
|  | restish | 62.3 | 112 | 50.7 |
| api, 100 pull requests, --jq | bh | 3.6 | 3.0 | 5.8 |
|  | curl and jaq | 27.5 | 33.5 | 16.2 |
|  | curl | 30.6 | 33.8 | 13.7 |
|  | hub and jaq | 33.9 | 40.6 | 16.3 |
|  | xh and jaq | 36.7 | 38.4 | 16.2 |
|  | gh-rs | 43.4 | 42.6 | 24.0 |
|  | gh | 62.8 | 90.0 | 48.5 |
|  | restish and jaq | 69.6 | 117 | 50.2 |
| api, 1000 pull requests | bh | 17.0 | 16.1 | 7.6 |
|  | curl | 29.2 | 28.9 | 13.6 |
|  | hub | 35.1 | 38.4 | 13.0 |
|  | xh | 42.0 | 42.2 | 20.4 |
|  | gh | 124 | 144 | 44.8 |
|  | gh-rs | 145 | 144 | 83.8 |
|  | restish | 375 | 606 | 219.2 |
| api, 1000 pull requests, --jq | bh | 19.5 | 18.6 | 18.6 |
|  | curl and jaq | 95.6 | 109 | 72.2 |
|  | hub and jaq | 105 | 125 | 72.3 |
|  | xh and jaq | 122 | 128 | 72.2 |
|  | curl | 124 | 138 | 52.2 |
|  | gh | 240 | 321 | 92.4 |
|  | gh-rs | 251 | 250 | 148.9 |
|  | restish and jaq | 441 | 680 | 220.6 |
| api --paginate, 10 pages, --jq | bh | 6.6 | 5.5 | 5.1 |
|  | hub and jaq | 47.6 | 61.7 | 13.1 |
|  | gh-rs | 89.1 | 87.4 | 51.6 |
|  | gh | 95.2 | 132 | 49.4 |
| pr view, title, state and text | gitar, its cache | 1.8 | 1.7 | 7.3 |
|  | bh | 1.8 | 1.2 | 4.0 |
|  | gitar | 3.5 | 2.7 | 9.2 |
|  | gh-rs | 5.0 | 4.3 | 10.1 |
|  | gcli | 17.2 | 16.9 | 13.5 |
|  | cha | 18.0 | 17.3 | 13.2 |
|  | hub | 25.6 | 29.5 | 13.1 |
|  | gh | 35.4 | 53.1 | 44.8 |
|  | octo and jaq | 65.1 | 136 | 28.1 |
| pr list, 30 | bh | 2.0 | 1.3 | 4.0 |
|  | gitar | 5.9 | 5.2 | 11.3 |
|  | gh-rs | 9.3 | 8.4 | 12.3 |
|  | gcli | 19.9 | 19.6 | 13.8 |
|  | hub | 29.9 | 35.5 | 14.6 |
|  | gh | 39.4 | 56.0 | 45.2 |
|  | octo and jaq | 68.5 | 146 | 28.9 |
|  | cha | 169 | 169 | 46.6 |
| pr diff, 300 KB | bh | 2.0 | 1.4 | 4.3 |
|  | curl | 18.5 | 18.4 | 13.6 |
|  | gh-rs | 24.5 | 23.8 | 10.4 |
|  | gh | 35.9 | 53.4 | 45.4 |
|  | cha | 52.4 | 51.9 | 38.2 |
| issue view, with 30 comments | bh | 2.0 | 1.5 | 4.4 |
|  | gcli | 17.2 | 17.0 | 13.6 |
|  | cha | 23.0 | 21.9 | 14.3 |
|  | gh | 35.2 | 52.1 | 45.1 |
| pr checks | bh | 1.9 | 1.3 | 4.0 |
|  | cha | 23.0 | 21.4 | 13.4 |
|  | gh | 35.3 | 54.5 | 45.4 |
| --version | bh | 0.5 | 0.4 | 1.8 |
|  | xh | 1.0 | 0.9 | 3.9 |
|  | cha | 1.0 | 1.0 | 4.2 |
|  | gh-rs | 1.1 | 1.1 | 4.7 |
|  | gitar | 1.3 | 1.2 | 5.3 |
|  | hub | 2.8 | 3.2 | 7.0 |
|  | gcli | 3.9 | 3.9 | 9.9 |
|  | curl | 4.4 | 4.4 | 11.6 |
|  | restish | 16.8 | 26.8 | 26.4 |
|  | gh | 22.4 | 38.5 | 40.0 |
|  | github-mcp-server | 41.5 | 74.0 | 32.4 |
|  | octo | 44.8 | 101 | 24.1 |
| handed over to gh | gh | 22.8 | 39.3 | 39.8 |
|  | bh | 23.7 | 40.1 | 40.1 |
| mcp, one pull request | MCP server, running | 0.7 |  | 46.3 |
|  | MCP server, started for it | 94.2 |  | 46.3 |
| api, one repository, --jq, 25 ms away | bh | 74.2 | 1.2 | 4.1 |
|  | curl and jaq | 80.9 | 21.8 | 13.6 |
|  | curl | 81.6 | 21.8 | 13.5 |
|  | gh-rs | 99.1 | 26.6 | 10.5 |
|  | hub and jaq | 99.7 | 36.7 | 12.9 |
|  | xh and jaq | 101 | 29.8 | 10.2 |
|  | restish and jaq | 104 | 50.3 | 32.0 |
|  | gh | 109 | 56.9 | 44.6 |
| api, 100 pull requests, --jq, 25 ms away | bh | 101 | 4.2 | 5.8 |
|  | curl and jaq | 106 | 31.6 | 16.2 |
|  | curl | 106 | 33.4 | 13.5 |
|  | hub and jaq | 123 | 44.4 | 16.3 |
|  | gh | 130 | 84.8 | 48.1 |
|  | xh and jaq | 132 | 40.3 | 16.2 |
|  | restish and jaq | 169 | 130 | 50.1 |
|  | gh-rs | 548 | 42.7 | 24.0 |
| api --paginate, 10 pages, --jq, 25 ms away | bh | 298 | 6.0 | 5.1 |
|  | hub and jaq | 336 | 68.2 | 12.9 |
|  | gh | 389 | 138 | 49.3 |
|  | gh-rs | 1395 | 95.2 | 51.7 |
| pr view, title, state and text, 25 ms away | gitar, its cache | 1.6 | 1.6 | 7.4 |
|  | bh | 73.7 | 1.0 | 4.0 |
|  | gitar | 75.3 | 2.6 | 9.2 |
|  | gcli | 78.8 | 17.0 | 13.6 |
|  | hub | 98.1 | 31.4 | 13.1 |
|  | gh-rs | 101 | 4.2 | 10.0 |
|  | gh | 106 | 51.5 | 44.6 |
|  | cha | 114 | 17.4 | 13.2 |
|  | octo and jaq | 136 | 138 | 28.3 |
| pr list, 30, 25 ms away | bh | 74.9 | 1.7 | 4.0 |
|  | gitar | 79.1 | 6.0 | 11.4 |
|  | hub | 106 | 42.1 | 14.7 |
|  | gh | 111 | 59.4 | 45.0 |
|  | octo and jaq | 148 | 185 | 28.8 |
|  | gcli | 226 | 20.3 | 13.7 |
|  | gh-rs | 251 | 9.7 | 12.3 |
|  | cha | 733 | 181 | 46.6 |
| pr diff, 300 KB, 25 ms away | bh | 98.7 | 1.5 | 4.3 |
|  | curl | 104 | 18.1 | 13.7 |
|  | gh | 160 | 60.4 | 45.5 |
|  | gh-rs | 193 | 24.2 | 10.3 |
|  | cha | 243 | 54.9 | 38.4 |
| issue view, with 30 comments, 25 ms away | bh | 74.7 | 1.6 | 4.5 |
|  | gcli | 103 | 17.3 | 13.6 |
|  | gh | 110 | 56.8 | 44.8 |
|  | cha | 216 | 22.1 | 14.2 |
| pr checks, 25 ms away | bh | 74.3 | 1.5 | 4.0 |
|  | gh | 136 | 60.8 | 45.0 |
|  | cha | 314 | 23.2 | 13.4 |
| mcp, one pull request, 25 ms away | MCP server, running | 24.9 |  | 45.1 |
|  | MCP server, started for it | 164 |  | 45.1 |

## Other sizes, two processors

The same with other contents and sizes, which weren't looked at while making bh faster.

| | program | ms | processor, ms | memory, MB |
|---|---|---|---|---|
| api, one repository | bh | 1.8 | 0.9 | 3.8 |
|  | curl | 18.9 | 18.5 | 13.6 |
|  | gh-rs | 26.1 | 25.7 | 9.9 |
|  | hub | 26.8 | 28.1 | 13.3 |
|  | xh | 27.0 | 26.5 | 8.4 |
|  | restish | 30.2 | 34.9 | 32.2 |
|  | gh | 38.8 | 45.3 | 45.6 |
| api, one repository, --jq | bh | 1.6 | 1.0 | 4.1 |
|  | curl and jaq | 18.8 | 20.3 | 13.5 |
|  | curl | 18.8 | 20.4 | 13.5 |
|  | gh-rs | 26.2 | 25.6 | 10.4 |
|  | hub and jaq | 26.2 | 29.0 | 13.2 |
|  | xh and jaq | 28.0 | 29.1 | 10.2 |
|  | restish and jaq | 28.9 | 33.6 | 32.3 |
|  | gh | 37.9 | 42.1 | 45.5 |
| api, 37 pull requests | bh | 2.5 | 1.7 | 4.3 |
|  | curl | 20.3 | 19.9 | 13.7 |
|  | hub | 27.8 | 29.1 | 13.3 |
|  | xh | 29.3 | 28.6 | 8.8 |
|  | gh-rs | 30.6 | 29.8 | 12.4 |
|  | gh | 44.0 | 49.4 | 45.2 |
|  | restish | 46.9 | 56.2 | 38.8 |
| api, 37 pull requests, --jq | bh | 3.1 | 2.1 | 4.7 |
|  | curl and jaq | 23.0 | 25.3 | 13.7 |
|  | curl | 24.2 | 26.5 | 13.6 |
|  | hub and jaq | 32.7 | 35.9 | 13.3 |
|  | xh and jaq | 32.8 | 34.0 | 12.2 |
|  | gh-rs | 35.0 | 33.9 | 15.2 |
|  | restish and jaq | 49.2 | 62.6 | 38.8 |
|  | gh | 50.8 | 57.8 | 46.7 |
| api, 700 pull requests | bh | 9.8 | 8.8 | 6.9 |
|  | curl | 24.9 | 24.2 | 13.6 |
|  | hub | 33.2 | 33.9 | 13.2 |
|  | xh | 38.6 | 38.1 | 16.9 |
|  | gh | 100 | 105 | 45.5 |
|  | gh-rs | 110 | 109 | 64.0 |
|  | restish | 317 | 415 | 197.0 |
| api, 700 pull requests, --jq | bh | 15.7 | 14.5 | 14.7 |
|  | curl and jaq | 85.4 | 97.3 | 54.2 |
|  | hub and jaq | 93.3 | 105 | 54.2 |
|  | xh and jaq | 102 | 107 | 54.2 |
|  | curl | 111 | 123 | 37.5 |
|  | gh | 203 | 229 | 79.9 |
|  | gh-rs | 211 | 210 | 107.2 |
|  | restish and jaq | 399 | 513 | 193.3 |
| api --paginate, 7 pages, --jq | bh | 4.3 | 2.6 | 4.3 |
|  | hub and jaq | 33.8 | 37.9 | 13.3 |
|  | gh-rs | 45.7 | 44.2 | 21.9 |
|  | gh | 58.2 | 64.5 | 47.2 |
| pr view, title, state and text | gitar, its cache | 2.0 | 2.0 | 7.4 |
|  | bh | 2.0 | 1.2 | 3.8 |
|  | gitar | 3.8 | 2.8 | 9.1 |
|  | gh-rs | 6.1 | 5.0 | 10.1 |
|  | cha | 19.5 | 18.5 | 13.2 |
|  | gcli | 20.7 | 20.2 | 13.5 |
|  | hub | 27.6 | 28.3 | 13.3 |
|  | gh | 40.0 | 44.4 | 45.3 |
|  | octo and jaq | 78.3 | 102 | 29.9 |
| pr list, 12 | bh | 2.4 | 1.4 | 4.0 |
|  | gitar | 6.3 | 5.3 | 11.4 |
|  | gh-rs | 8.2 | 6.5 | 10.9 |
|  | gcli | 20.8 | 20.4 | 13.7 |
|  | hub | 27.6 | 29.2 | 13.7 |
|  | gh | 44.7 | 51.4 | 45.0 |
|  | octo and jaq | 80.3 | 110 | 30.8 |
|  | cha | 194 | 193 | 46.6 |
| pr diff, 500 KB | bh | 2.4 | 1.7 | 4.6 |
|  | curl | 20.5 | 20.3 | 13.7 |
|  | gh-rs | 25.8 | 25.1 | 10.8 |
|  | gh | 42.5 | 48.5 | 46.2 |
|  | cha | 82.9 | 82.3 | 56.1 |
| issue view, with 12 comments | bh | 1.6 | 1.2 | 4.1 |
|  | gcli | 17.4 | 17.2 | 13.6 |
|  | cha | 19.6 | 18.8 | 13.2 |
|  | gh | 37.8 | 43.9 | 45.4 |
| pr checks | bh | 1.8 | 1.1 | 4.1 |
|  | cha | 21.8 | 19.8 | 13.3 |
|  | gh | 35.8 | 39.2 | 45.7 |
| --version | bh | 0.4 | 0.3 | 1.7 |
|  | cha | 0.8 | 0.8 | 4.2 |
|  | xh | 0.9 | 0.8 | 3.9 |
|  | gh-rs | 0.9 | 0.9 | 4.7 |
|  | gitar | 1.1 | 1.1 | 5.3 |
|  | hub | 2.3 | 2.5 | 6.8 |
|  | gcli | 3.4 | 3.4 | 9.9 |
|  | curl | 3.9 | 3.9 | 11.6 |
|  | restish | 15.3 | 16.4 | 26.8 |
|  | gh | 22.2 | 25.5 | 40.3 |
|  | octo | 35.9 | 45.1 | 24.7 |
|  | github-mcp-server | 38.6 | 43.2 | 32.7 |
| handed over to gh | gh | 20.1 | 23.4 | 40.2 |
|  | bh | 20.5 | 24.0 | 40.5 |
| mcp, one pull request | MCP server, running | 0.4 |  | 45.5 |
|  | MCP server, started for it | 91.8 |  | 45.5 |
| api, one repository, --jq, 60 ms away | bh | 183 | 1.8 | 4.1 |
|  | curl | 191 | 22.5 | 13.5 |
|  | curl and jaq | 191 | 23.3 | 13.5 |
|  | xh and jaq | 213 | 33.6 | 10.1 |
|  | hub and jaq | 213 | 38.4 | 13.5 |
|  | gh | 216 | 40.4 | 44.9 |
|  | gh-rs | 219 | 37.7 | 10.5 |
|  | restish and jaq | 221 | 48.5 | 31.9 |
| api, 37 pull requests, --jq, 60 ms away | bh | 184 | 2.1 | 4.7 |
|  | curl and jaq | 191 | 23.5 | 13.7 |
|  | curl | 192 | 25.7 | 13.6 |
|  | hub and jaq | 209 | 30.9 | 13.3 |
|  | xh and jaq | 212 | 32.6 | 12.2 |
|  | gh | 224 | 48.0 | 46.0 |
|  | restish and jaq | 225 | 52.8 | 38.8 |
|  | gh-rs | 633 | 32.4 | 15.4 |
| api --paginate, 7 pages, --jq, 60 ms away | bh | 550 | 4.5 | 4.3 |
|  | hub and jaq | 581 | 48.1 | 13.3 |
|  | gh | 607 | 76.3 | 47.4 |
|  | gh-rs | 1073 | 49.0 | 21.8 |
| pr view, title, state and text, 60 ms away | gitar, its cache | 1.9 | 1.8 | 7.4 |
|  | bh | 183 | 1.6 | 3.9 |
|  | gitar | 184 | 3.2 | 9.1 |
|  | gcli | 188 | 18.2 | 13.6 |
|  | hub | 205 | 25.7 | 13.2 |
|  | gh | 217 | 40.8 | 46.0 |
|  | octo and jaq | 246 | 88.0 | 29.4 |
|  | gh-rs | 247 | 5.2 | 10.0 |
|  | cha | 260 | 18.4 | 13.4 |
| pr list, 12, 60 ms away | bh | 184 | 2.5 | 4.1 |
|  | gitar | 187 | 6.1 | 11.3 |
|  | hub | 211 | 32.9 | 13.6 |
|  | gh | 231 | 57.0 | 45.7 |
|  | octo and jaq | 263 | 114 | 31.2 |
|  | gh-rs | 370 | 8.4 | 10.5 |
|  | gcli | 551 | 21.9 | 13.6 |
|  | cha | 1603 | 187 | 46.5 |
| pr diff, 500 KB, 60 ms away | bh | 244 | 2.4 | 4.6 |
|  | curl | 250 | 20.4 | 13.7 |
|  | gh | 340 | 47.4 | 46.1 |
|  | gh-rs | 687 | 26.1 | 10.7 |
|  | cha | 794 | 82.8 | 56.1 |
| issue view, with 12 comments, 60 ms away | bh | 184 | 2.1 | 4.1 |
|  | gh | 222 | 47.0 | 45.1 |
|  | gcli | 249 | 18.6 | 13.5 |
|  | cha | 505 | 22.5 | 13.2 |
| pr checks, 60 ms away | bh | 183 | 1.9 | 4.1 |
|  | gh | 281 | 45.5 | 45.5 |
|  | cha | 749 | 23.7 | 13.4 |
| mcp, one pull request, 60 ms away | MCP server, running | 61.7 |  | 45.7 |
|  | MCP server, started for it | 282 |  | 45.7 |
<!-- /numbers -->

## How it was measured

Every call starts a program, sends its question and prints the answer. The programs take turns on the test machine, 16 threads of an AMD EPYC (family 26, model 2), on 23 December 2026, and the numbers are medians. The server is a stand-in on the same machine that speaks real TLS and sends compressed replies shaped like GitHub's from memory. In the rows that say so it is put 25 or 60 ms away. GitHub itself takes another 300 to 450 ms for each request, whoever asks. Memory is the peak of the largest process. Two runs of the same build differ by about 10% on calls under 10 ms, and more when the machine is restless, so less than 10% counts as level. Only times from one run are put side by side.

The row "handed over to gh" is `gh config get git_protocol`. bh passed that on to gh once and answers it itself now. A call that is still passed on takes as long as gh and 0.2 to 0.5 ms more.

Replies up to about 100 KB come a round trip sooner in the rows with a distance than they would over a real network, for every program that has room for them: packets between two programs on one machine are 64 KB large.

Before a row is measured, every program has to give the right answer: the same bytes or JSON as gh, or, where a client has a format of its own, all the facts that were asked for.

## Who is in it

| Program | Version | Written in | What it does differently |
|---|---|---|---|
| [gh](https://github.com/cli/cli) | 2.108.0 | Go | the original |
| [gh-rs](https://github.com/AkashPriyadarshii/gh-rs) | 0.3.0, e76ed8b | Rust | The nearest to gh: `api`, `pr`, `issue` with `--json` and `--jq`. Prints every field, indented, and asks for uncompressed replies. It couldn't open its keychain on the test machine, so it got the token in the variable meant for its tests, which spares it that step |
| [gitar](https://github.com/jordilin/gitar) | 1.1.14 | Rust | Prints a table with title, branch, author and date, without the text. Trusts a list of authorities built into it, so it was built again with the one of the test. By default it answers from a cache on disk without asking GitHub; that is shown but isn't counted, since the answer can be old |
| [cha](https://github.com/mintktkr/cha) | 0.2.0 | Bend | Its own field names, all values as text. Lists ask for 100 entries at least |
| [gcli](https://github.com/herrhotzenplotz/gcli) | 2.14.1 | C | Text for people. Asks for uncompressed replies. Its `diff` gets JSON instead of a diff, since it sends the wanted type in the wrong header, so it isn't in that row |
| [hub](https://github.com/mislav/hub) | 2.14.2 | Go | Formats of its own; with `jaq` for filters. No longer developed |
| [octo-cli](https://github.com/octo-cli/octo-cli) | 0.23.0 | Go | One command for each REST address, whole replies; with `jaq` to pick the fields |
| [restish](https://github.com/rest-sh/restish) | 2.3.0 | Go | Any REST API; prints JSON indented and in order |
| [xh](https://github.com/ducaale/xh) | 0.26.3 | Rust | Any HTTP address; with `jaq` for filters |
| curl | 8.5.0 | C | Any address; with `jq` 1.7 or [jaq](https://github.com/01mf02/jaq) 3.2.0, whichever was faster |

[GitHub's MCP server](https://github.com/github/github-mcp-server) 2.4.2 answers the same questions for agents, but it isn't a command: an agent keeps it running, with 46 MB and a connection that stays open. A question to a running server skips the start and two of the three round trips, which no program that starts for each call can match. Its two rows, `mcp`, stand beside the others and aren't counted. bh had such a helper once. It was taken out, because it kept the token in memory between calls.

Left out: `glab`, `tea`, `fj` and other clients that don't speak to GitHub; `gh-repo-cli`, `gaighcli` and other programs that start gh; `ghi`, `ok.sh` and `node gh`, which start Ruby, a shell and curl, or Node for each call; terminal interfaces such as `gh-dash` and `gitv`; and small clients that read neither pull requests nor any address, such as `gh-cli` by aslamplr, which is for repositories and secrets.

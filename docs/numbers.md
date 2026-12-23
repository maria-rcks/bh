# Numbers

Measured with `bench/run.sh --rivals` and `bench/run.sh --rivals --second`, which fetch and build the other clients first (`bench/rivals.sh` says what that needs); `bench/publish.py` writes them here and draws the README's picture. bench/results has the files, also those of the comparison between versions of bh.

<!-- numbers -->
Fastest in 31 of 44 tests, tied in 11, behind in 2. Least memory in 42 of 44 tests, tied in 0, behind in 2.

Behind in time: handed over to gh, 1% behind gh; handed over to gh (second set), 3% behind gh.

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
| bh | 5.23 |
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
| api, one repository | bh | 1.8 | 1.2 | 3.9 |
|  | curl | 18.8 | 18.6 | 13.5 |
|  | hub | 26.5 | 31.1 | 12.9 |
|  | xh | 27.4 | 26.8 | 8.4 |
|  | gh-rs | 27.6 | 27.1 | 10.0 |
|  | restish | 28.4 | 45.5 | 31.8 |
|  | gh | 35.2 | 54.0 | 44.4 |
| api, one repository, --jq | bh | 1.8 | 1.2 | 4.0 |
|  | curl | 18.6 | 20.3 | 13.5 |
|  | curl and jaq | 19.2 | 20.9 | 13.5 |
|  | hub and jaq | 25.5 | 31.6 | 13.1 |
|  | gh-rs | 26.3 | 25.7 | 10.4 |
|  | restish and jaq | 27.3 | 47.0 | 32.0 |
|  | xh and jaq | 27.4 | 29.1 | 10.2 |
|  | gh | 35.4 | 55.0 | 44.5 |
| api, 100 pull requests | bh | 3.7 | 3.0 | 6.2 |
|  | curl | 19.5 | 19.2 | 13.7 |
|  | hub | 28.2 | 32.2 | 13.1 |
|  | xh | 29.6 | 29.2 | 9.7 |
|  | gh-rs | 34.5 | 33.9 | 17.1 |
|  | gh | 46.7 | 66.4 | 44.7 |
|  | restish | 62.8 | 114 | 51.1 |
| api, 100 pull requests, --jq | bh | 4.1 | 3.1 | 5.8 |
|  | curl and jaq | 29.5 | 33.4 | 16.3 |
|  | curl | 36.8 | 40.5 | 13.6 |
|  | hub and jaq | 37.8 | 47.1 | 16.2 |
|  | xh and jaq | 40.8 | 43.3 | 16.3 |
|  | gh-rs | 46.3 | 45.5 | 24.1 |
|  | gh | 65.7 | 96.8 | 48.8 |
|  | restish and jaq | 80.9 | 142 | 50.6 |
| api, 1000 pull requests | bh | 24.6 | 23.6 | 7.7 |
|  | curl | 28.2 | 27.9 | 13.6 |
|  | hub | 40.7 | 45.5 | 13.1 |
|  | xh | 44.0 | 43.7 | 20.4 |
|  | gh | 134 | 155 | 44.4 |
|  | gh-rs | 162 | 162 | 83.6 |
|  | restish | 395 | 664 | 220.2 |
| api, 1000 pull requests, --jq | bh | 19.7 | 18.8 | 18.5 |
|  | curl and jaq | 114 | 128 | 72.2 |
|  | hub and jaq | 118 | 140 | 72.2 |
|  | xh and jaq | 134 | 140 | 72.2 |
|  | curl | 135 | 148 | 52.2 |
|  | gh | 252 | 343 | 94.0 |
|  | gh-rs | 258 | 257 | 148.8 |
|  | restish and jaq | 454 | 701 | 218.5 |
| api --paginate, 10 pages, --jq | bh | 6.9 | 5.7 | 5.0 |
|  | hub and jaq | 49.1 | 63.3 | 13.2 |
|  | gh-rs | 91.9 | 90.6 | 51.7 |
|  | gh | 102 | 143 | 49.4 |
| pr view, title, state and text | gitar, its cache | 2.0 | 1.9 | 7.4 |
|  | bh | 2.0 | 1.4 | 4.0 |
|  | gitar | 4.0 | 3.1 | 9.2 |
|  | gh-rs | 5.9 | 5.0 | 10.0 |
|  | gcli | 18.6 | 18.3 | 13.5 |
|  | cha | 19.1 | 18.3 | 13.2 |
|  | hub | 28.2 | 32.6 | 12.9 |
|  | gh | 40.0 | 59.2 | 44.9 |
|  | octo and jaq | 74.8 | 156 | 28.2 |
| pr list, 30 | bh | 2.5 | 1.6 | 4.0 |
|  | gitar | 6.7 | 5.7 | 11.3 |
|  | gh-rs | 10.9 | 9.5 | 12.4 |
|  | gcli | 20.9 | 20.4 | 13.8 |
|  | hub | 37.4 | 43.8 | 14.4 |
|  | gh | 40.0 | 60.4 | 45.0 |
|  | octo and jaq | 84.6 | 180 | 28.3 |
|  | cha | 192 | 191 | 46.5 |
| pr diff, 300 KB | bh | 2.7 | 1.7 | 4.4 |
|  | curl | 20.5 | 20.1 | 13.7 |
|  | gh-rs | 26.5 | 25.4 | 10.5 |
|  | gh | 41.0 | 61.3 | 45.4 |
|  | cha | 57.4 | 56.6 | 38.3 |
| issue view, with 30 comments | bh | 2.7 | 1.7 | 4.5 |
|  | gcli | 18.8 | 18.2 | 13.6 |
|  | cha | 25.5 | 24.0 | 14.3 |
|  | gh | 41.3 | 61.1 | 44.8 |
| pr checks | bh | 2.1 | 1.4 | 4.0 |
|  | cha | 24.1 | 21.9 | 13.4 |
|  | gh | 39.8 | 58.7 | 45.1 |
| --version | bh | 0.4 | 0.4 | 1.7 |
|  | cha | 1.0 | 1.0 | 4.2 |
|  | xh | 1.1 | 1.0 | 3.9 |
|  | gh-rs | 1.1 | 1.1 | 4.7 |
|  | gitar | 1.4 | 1.3 | 5.3 |
|  | hub | 2.9 | 3.3 | 7.0 |
|  | gcli | 3.9 | 3.8 | 9.9 |
|  | curl | 4.6 | 4.5 | 11.7 |
|  | restish | 16.6 | 26.9 | 26.4 |
|  | gh | 22.3 | 38.1 | 39.8 |
|  | github-mcp-server | 40.1 | 71.4 | 32.4 |
|  | octo | 43.5 | 98.6 | 23.9 |
| handed over to gh | bh | 22.2 | 37.8 | 40.0 |
|  | gh | 22.2 | 38.1 | 39.8 |
| mcp, one pull request | MCP server, running | 0.6 |  | 46.0 |
|  | MCP server, started for it | 88.3 |  | 46.0 |
| api, one repository, --jq, 25 ms away | bh | 75.0 | 1.8 | 4.2 |
|  | curl and jaq | 81.1 | 20.9 | 13.6 |
|  | curl | 84.0 | 30.3 | 13.5 |
|  | gh-rs | 99.4 | 26.4 | 10.5 |
|  | xh and jaq | 102 | 31.2 | 10.2 |
|  | hub and jaq | 104 | 38.4 | 13.1 |
|  | restish and jaq | 105 | 50.7 | 32.0 |
|  | gh | 113 | 60.2 | 44.5 |
| api, 100 pull requests, --jq, 25 ms away | bh | 102 | 4.5 | 5.8 |
|  | curl and jaq | 107 | 35.2 | 16.2 |
|  | curl | 109 | 46.8 | 13.7 |
|  | hub and jaq | 131 | 56.5 | 16.2 |
|  | xh and jaq | 137 | 45.4 | 16.2 |
|  | gh | 142 | 94.6 | 48.1 |
|  | restish and jaq | 174 | 135 | 50.4 |
|  | gh-rs | 562 | 55.2 | 24.1 |
| api --paginate, 10 pages, --jq, 25 ms away | bh | 301 | 8.4 | 5.1 |
|  | hub and jaq | 356 | 91.8 | 13.0 |
|  | gh | 413 | 172 | 49.1 |
|  | gh-rs | 994 | 127 | 51.5 |
| pr view, title, state and text, 25 ms away | gitar, its cache | 2.5 | 2.5 | 7.3 |
|  | bh | 75.7 | 2.1 | 4.0 |
|  | gitar | 76.9 | 3.3 | 9.1 |
|  | gcli | 80.6 | 19.2 | 13.5 |
|  | hub | 103 | 35.8 | 13.1 |
|  | gh-rs | 104 | 5.9 | 10.0 |
|  | cha | 117 | 19.6 | 13.2 |
|  | gh | 117 | 67.7 | 44.9 |
|  | octo and jaq | 161 | 186 | 28.1 |
| pr list, 30, 25 ms away | bh | 75.3 | 1.8 | 4.0 |
|  | gitar | 80.9 | 7.1 | 11.3 |
|  | hub | 111 | 47.9 | 14.7 |
|  | gh | 125 | 78.1 | 44.8 |
|  | octo and jaq | 159 | 199 | 29.2 |
|  | gcli | 227 | 22.1 | 13.7 |
|  | gh-rs | 254 | 13.0 | 12.4 |
|  | cha | 740 | 192 | 46.5 |
| pr diff, 300 KB, 25 ms away | bh | 100 | 2.3 | 4.3 |
|  | curl | 106 | 21.1 | 13.6 |
|  | gh | 164 | 70.2 | 45.6 |
|  | gh-rs | 195 | 25.9 | 10.6 |
|  | cha | 246 | 57.5 | 38.3 |
| issue view, with 30 comments, 25 ms away | bh | 75.2 | 2.3 | 4.5 |
|  | gcli | 104 | 17.9 | 13.6 |
|  | gh | 113 | 62.4 | 44.7 |
|  | cha | 218 | 24.3 | 14.2 |
| pr checks, 25 ms away | bh | 74.8 | 1.6 | 4.0 |
|  | gh | 138 | 62.6 | 45.2 |
|  | cha | 317 | 25.4 | 13.4 |
| mcp, one pull request, 25 ms away | MCP server, running | 25.4 |  | 46.4 |
|  | MCP server, started for it | 165 |  | 46.4 |

## Other sizes, two processors

The same with other contents and sizes, which weren't looked at while making bh faster.

| | program | ms | processor, ms | memory, MB |
|---|---|---|---|---|
| api, one repository | bh | 1.8 | 1.1 | 3.9 |
|  | curl | 18.6 | 18.3 | 13.5 |
|  | hub | 24.8 | 25.8 | 13.3 |
|  | gh-rs | 26.4 | 25.6 | 9.9 |
|  | xh | 27.3 | 26.6 | 8.4 |
|  | restish | 28.4 | 30.9 | 32.3 |
|  | gh | 37.4 | 43.3 | 45.4 |
| api, one repository, --jq | bh | 2.0 | 1.0 | 4.1 |
|  | curl and jaq | 18.7 | 19.9 | 13.5 |
|  | curl | 18.9 | 20.1 | 13.5 |
|  | hub and jaq | 24.6 | 26.1 | 13.3 |
|  | gh-rs | 26.5 | 25.4 | 10.5 |
|  | xh and jaq | 27.4 | 28.0 | 10.2 |
|  | restish and jaq | 27.5 | 31.2 | 32.4 |
|  | gh | 35.5 | 38.0 | 45.0 |
| api, 37 pull requests | bh | 2.1 | 1.5 | 4.4 |
|  | curl | 19.0 | 18.6 | 13.6 |
|  | hub | 24.7 | 25.6 | 13.2 |
|  | xh | 28.3 | 27.7 | 8.8 |
|  | gh-rs | 28.6 | 27.9 | 12.3 |
|  | restish | 38.4 | 43.9 | 39.0 |
|  | gh | 38.7 | 42.3 | 45.4 |
| api, 37 pull requests, --jq | bh | 2.2 | 1.6 | 4.7 |
|  | curl and jaq | 20.2 | 22.5 | 13.7 |
|  | curl | 22.3 | 24.5 | 13.7 |
|  | hub and jaq | 26.7 | 30.4 | 13.2 |
|  | xh and jaq | 29.8 | 30.9 | 12.2 |
|  | gh-rs | 31.1 | 30.6 | 15.4 |
|  | gh | 39.9 | 44.1 | 46.9 |
|  | restish and jaq | 40.0 | 49.1 | 38.8 |
| api, 700 pull requests | bh | 9.0 | 8.5 | 7.0 |
|  | curl | 24.1 | 23.8 | 13.7 |
|  | hub | 30.3 | 30.8 | 13.2 |
|  | xh | 35.6 | 35.9 | 16.9 |
|  | gh | 93.1 | 99.4 | 45.2 |
|  | gh-rs | 106 | 105 | 63.9 |
|  | restish | 276 | 348 | 195.9 |
| api, 700 pull requests, --jq | bh | 13.3 | 12.5 | 14.7 |
|  | curl and jaq | 73.5 | 83.4 | 54.2 |
|  | hub and jaq | 84.2 | 96.0 | 54.2 |
|  | xh and jaq | 90.1 | 94.1 | 54.2 |
|  | curl | 94.4 | 104 | 37.4 |
|  | gh | 166 | 190 | 78.9 |
|  | gh-rs | 173 | 173 | 106.9 |
|  | restish and jaq | 322 | 412 | 197.6 |
| api --paginate, 7 pages, --jq | bh | 3.9 | 2.3 | 4.4 |
|  | hub and jaq | 31.5 | 35.7 | 13.3 |
|  | gh-rs | 40.8 | 39.5 | 21.9 |
|  | gh | 54.8 | 62.6 | 47.2 |
| pr view, title, state and text | gitar, its cache | 1.6 | 1.6 | 7.4 |
|  | bh | 1.6 | 1.1 | 3.9 |
|  | gitar | 3.5 | 2.5 | 9.2 |
|  | gh-rs | 4.7 | 4.2 | 10.0 |
|  | gcli | 16.8 | 16.6 | 13.5 |
|  | cha | 17.1 | 16.6 | 13.1 |
|  | hub | 24.5 | 25.7 | 13.3 |
|  | gh | 35.7 | 40.5 | 45.2 |
|  | octo and jaq | 69.5 | 96.0 | 30.6 |
| pr list, 12 | bh | 1.6 | 1.1 | 4.1 |
|  | gitar | 5.3 | 4.8 | 11.3 |
|  | gh-rs | 6.1 | 5.5 | 10.8 |
|  | gcli | 18.1 | 17.8 | 13.7 |
|  | hub | 24.7 | 26.5 | 13.6 |
|  | gh | 35.5 | 40.3 | 45.5 |
|  | octo and jaq | 69.2 | 92.7 | 29.7 |
|  | cha | 166 | 165 | 46.6 |
| pr diff, 500 KB | bh | 2.1 | 1.5 | 4.6 |
|  | curl | 18.1 | 17.9 | 13.7 |
|  | gh-rs | 24.0 | 23.4 | 11.1 |
|  | gh | 34.8 | 38.2 | 46.4 |
|  | cha | 75.0 | 74.5 | 56.1 |
| issue view, with 12 comments | bh | 1.6 | 1.1 | 4.2 |
|  | gcli | 15.9 | 15.7 | 13.5 |
|  | cha | 18.2 | 17.2 | 13.3 |
|  | gh | 31.2 | 34.7 | 45.2 |
| pr checks | bh | 1.6 | 0.9 | 4.0 |
|  | cha | 19.9 | 18.4 | 13.3 |
|  | gh | 31.2 | 34.4 | 45.8 |
| --version | bh | 0.3 | 0.3 | 1.6 |
|  | cha | 0.8 | 0.8 | 4.2 |
|  | xh | 0.8 | 0.8 | 3.9 |
|  | gh-rs | 0.9 | 0.9 | 4.7 |
|  | gitar | 1.1 | 1.1 | 5.3 |
|  | hub | 2.2 | 2.4 | 6.9 |
|  | gcli | 3.4 | 3.3 | 9.9 |
|  | curl | 3.6 | 3.6 | 11.6 |
|  | restish | 14.9 | 16.2 | 26.9 |
|  | gh | 20.5 | 23.5 | 40.4 |
|  | octo | 34.0 | 42.4 | 24.4 |
|  | github-mcp-server | 36.3 | 41.5 | 32.6 |
| handed over to gh | gh | 23.7 | 28.4 | 40.2 |
|  | bh | 24.4 | 28.9 | 40.3 |
| mcp, one pull request | MCP server, running | 0.4 |  | 45.0 |
|  | MCP server, started for it | 94.1 |  | 45.0 |
| api, one repository, --jq, 60 ms away | bh | 184 | 1.9 | 4.1 |
|  | curl and jaq | 190 | 23.6 | 13.5 |
|  | curl | 190 | 22.3 | 13.5 |
|  | hub and jaq | 207 | 28.9 | 13.2 |
|  | gh-rs | 207 | 25.9 | 10.2 |
|  | xh and jaq | 209 | 29.3 | 10.2 |
|  | restish and jaq | 211 | 37.1 | 32.1 |
|  | gh | 222 | 45.8 | 44.9 |
| api, 37 pull requests, --jq, 60 ms away | bh | 184 | 2.5 | 4.7 |
|  | curl and jaq | 194 | 26.3 | 13.7 |
|  | curl | 194 | 26.1 | 13.7 |
|  | hub and jaq | 209 | 34.0 | 13.2 |
|  | xh and jaq | 213 | 33.7 | 12.2 |
|  | gh | 225 | 50.5 | 46.7 |
|  | restish and jaq | 228 | 58.5 | 38.7 |
|  | gh-rs | 633 | 34.8 | 15.2 |
| api --paginate, 7 pages, --jq, 60 ms away | bh | 550 | 5.0 | 4.4 |
|  | hub and jaq | 581 | 47.8 | 13.3 |
|  | gh | 616 | 84.0 | 47.2 |
|  | gh-rs | 1079 | 55.8 | 21.9 |
| pr view, title, state and text, 60 ms away | gitar, its cache | 1.8 | 1.7 | 7.3 |
|  | bh | 184 | 2.0 | 3.9 |
|  | gitar | 185 | 3.2 | 9.2 |
|  | gcli | 189 | 19.6 | 13.5 |
|  | hub | 208 | 30.1 | 13.3 |
|  | gh | 224 | 49.3 | 45.5 |
|  | gh-rs | 248 | 6.0 | 9.9 |
|  | octo and jaq | 250 | 92.0 | 30.3 |
|  | cha | 261 | 19.3 | 12.9 |
| pr list, 12, 60 ms away | bh | 183 | 1.9 | 4.1 |
|  | gitar | 187 | 5.9 | 11.3 |
|  | hub | 210 | 31.6 | 13.6 |
|  | gh | 216 | 40.4 | 45.5 |
|  | octo and jaq | 259 | 107 | 29.7 |
|  | gh-rs | 369 | 7.3 | 10.6 |
|  | gcli | 551 | 22.0 | 13.8 |
|  | cha | 1599 | 191 | 46.6 |
| pr diff, 500 KB, 60 ms away | bh | 244 | 2.6 | 4.5 |
|  | curl | 251 | 22.1 | 13.7 |
|  | gh | 343 | 51.3 | 46.2 |
|  | gh-rs | 686 | 27.4 | 10.8 |
|  | cha | 798 | 86.5 | 56.1 |
| issue view, with 12 comments, 60 ms away | bh | 184 | 2.1 | 4.1 |
|  | gh | 223 | 50.1 | 45.1 |
|  | gcli | 250 | 20.3 | 13.5 |
|  | cha | 505 | 22.3 | 13.2 |
| pr checks, 60 ms away | bh | 183 | 1.9 | 3.9 |
|  | gh | 285 | 50.5 | 46.1 |
|  | cha | 750 | 25.2 | 13.3 |
| mcp, one pull request, 60 ms away | MCP server, running | 61.8 |  | 43.8 |
|  | MCP server, started for it | 279 |  | 43.8 |
<!-- /numbers -->

## How it was measured

Every call starts a program, sends its question and prints the answer. The programs take turns on the test machine, 16 threads of an AMD EPYC (family 26, model 2), on 23 December 2026, and the numbers are medians. The server is a stand-in on the same machine that speaks real TLS and sends compressed replies shaped like GitHub's from memory. In the rows that say so it is put 25 or 60 ms away. GitHub itself takes another 300 to 450 ms for each request, whoever asks. Memory is the peak of the largest process. Two runs of the same build differ by about 10% on calls under 10 ms, and more when the machine is restless, so less than 10% counts as level. Only times from one run are put side by side.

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

# Numbers

Measured with `bench/run.sh --rivals` and `bench/run.sh --rivals --second`, which fetch and build the other clients first (`bench/rivals.sh` says what that needs); `bench/publish.py` writes them here and draws the README's picture. bench/results has the files, also those of the comparison between versions of bh.

<!-- numbers -->
Fastest in 39 of 44 tests, tied in 5, behind in 0. Least memory in 44 of 44 tests, tied in 0, behind in 0.

Behind in time: nowhere.

Behind in memory: nowhere.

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
| cha | 5.72 |
| bh | 5.98 |
| hub | 9.81 |
| gitar | 10.62 |
| xh | 11.16 |
| octo | 11.95 |
| gh-rs | 13.95 |
| github-mcp-server | 30.90 |
| restish | 33.54 |
| gh | 41.72 |

## Every row

| | program | ms | processor, ms | memory, MB |
|---|---|---|---|---|
| api, one repository | bh | 3.1 | 1.7 | 4.3 |
|  | curl | 24.5 | 23.9 | 13.8 |
|  | gh-rs | 32.6 | 31.2 | 11.1 |
|  | hub | 34.5 | 40.3 | 13.1 |
|  | restish | 37.0 | 52.9 | 34.0 |
|  | xh | 37.1 | 36.1 | 9.8 |
|  | gh | 50.0 | 75.9 | 44.3 |
| api, one repository, --jq | bh | 3.3 | 1.8 | 4.6 |
|  | curl and jaq | 24.8 | 25.9 | 13.9 |
|  | curl | 27.9 | 29.2 | 13.9 |
|  | hub and jaq | 34.0 | 41.2 | 13.2 |
|  | xh and jaq | 36.6 | 37.8 | 11.1 |
|  | gh-rs | 37.8 | 36.6 | 11.6 |
|  | restish and jaq | 40.1 | 60.4 | 34.2 |
|  | gh | 48.5 | 67.3 | 44.9 |
| api, 100 pull requests | bh | 5.8 | 4.3 | 4.7 |
|  | curl | 32.1 | 30.8 | 13.8 |
|  | hub | 39.6 | 46.9 | 13.1 |
|  | xh | 44.6 | 43.2 | 11.1 |
|  | gh-rs | 58.3 | 55.4 | 18.4 |
|  | gh | 70.2 | 111 | 44.4 |
|  | restish | 94.5 | 131 | 52.4 |
| api, 100 pull requests, --jq | bh | 5.6 | 4.2 | 6.3 |
|  | curl and jaq | 31.4 | 35.6 | 17.1 |
|  | curl | 38.2 | 41.8 | 13.9 |
|  | xh and jaq | 42.0 | 45.0 | 17.1 |
|  | hub and jaq | 46.6 | 59.1 | 17.0 |
|  | gh-rs | 67.8 | 65.8 | 25.4 |
|  | gh | 74.8 | 107 | 48.2 |
|  | restish and jaq | 89.4 | 132 | 51.3 |
| api, 1000 pull requests | bh | 24.6 | 22.7 | 7.2 |
|  | curl | 30.6 | 30.2 | 14.0 |
|  | xh | 53.5 | 54.1 | 22.0 |
|  | hub | 60.9 | 70.4 | 12.8 |
|  | gh | 166 | 212 | 44.5 |
|  | gh-rs | 213 | 201 | 85.0 |
|  | restish | 522 | 813 | 220.9 |
| api, 1000 pull requests, --jq | bh | 24.8 | 23.1 | 19.0 |
|  | curl and jaq | 138 | 158 | 73.1 |
|  | hub and jaq | 149 | 185 | 73.1 |
|  | xh and jaq | 161 | 182 | 73.0 |
|  | curl | 170 | 189 | 52.1 |
|  | gh-rs | 312 | 310 | 150.1 |
|  | gh | 335 | 431 | 93.7 |
|  | restish and jaq | 578 | 869 | 206.1 |
| api --paginate, 10 pages, --jq | bh | 14.0 | 9.3 | 5.6 |
|  | hub and jaq | 75.1 | 99.9 | 13.4 |
|  | gh-rs | 156 | 148 | 53.0 |
|  | gh | 161 | 213 | 49.7 |
| pr view, title, state and text | gitar, its cache | 2.4 | 2.4 | 7.8 |
|  | bh | 3.5 | 1.9 | 4.4 |
|  | gitar | 4.7 | 3.4 | 9.4 |
|  | gh-rs | 7.8 | 6.5 | 10.7 |
|  | gcli | 25.9 | 25.2 | 14.0 |
|  | cha | 26.9 | 25.7 | 13.7 |
|  | hub | 36.5 | 43.5 | 13.2 |
|  | gh | 56.3 | 87.2 | 45.2 |
|  | octo and jaq | 107 | 196 | 30.3 |
| pr list, 30 | bh | 3.8 | 2.1 | 4.4 |
|  | gitar | 7.7 | 6.0 | 11.5 |
|  | gh-rs | 16.9 | 15.0 | 12.9 |
|  | gcli | 25.8 | 25.2 | 14.1 |
|  | hub | 40.4 | 49.5 | 14.6 |
|  | gh | 45.3 | 67.0 | 45.1 |
|  | octo and jaq | 94.8 | 165 | 29.8 |
|  | cha | 209 | 207 | 47.3 |
| pr diff, 300 KB | bh | 3.9 | 2.2 | 4.7 |
|  | curl | 28.4 | 27.5 | 13.9 |
|  | gh-rs | 35.6 | 34.3 | 11.6 |
|  | gh | 58.9 | 82.3 | 45.4 |
|  | cha | 64.3 | 63.2 | 39.4 |
| issue view, with 30 comments | bh | 3.7 | 2.4 | 4.8 |
|  | gcli | 25.7 | 24.6 | 14.0 |
|  | cha | 32.5 | 29.8 | 14.7 |
|  | gh | 52.8 | 74.2 | 44.9 |
| pr checks | bh | 3.7 | 2.3 | 4.2 |
|  | cha | 32.9 | 29.3 | 14.1 |
|  | gh | 54.0 | 78.2 | 45.3 |
| --version | bh | 0.8 | 0.8 | 2.2 |
|  | xh | 1.1 | 1.0 | 4.9 |
|  | cha | 1.4 | 1.3 | 5.1 |
|  | gh-rs | 1.4 | 1.4 | 5.7 |
|  | gitar | 1.7 | 1.5 | 5.6 |
|  | hub | 3.5 | 4.1 | 7.7 |
|  | gcli | 5.1 | 5.0 | 10.2 |
|  | curl | 6.3 | 6.2 | 11.8 |
|  | restish | 22.3 | 33.5 | 29.2 |
|  | gh | 32.0 | 51.2 | 39.9 |
|  | octo | 58.2 | 113 | 26.0 |
|  | github-mcp-server | 58.6 | 97.5 | 34.4 |
| handed over to gh | bh | 0.9 | 0.8 | 2.2 |
|  | gh | 36.9 | 60.9 | 39.8 |
| mcp, one pull request | MCP server, running | 2.0 |  | 47.9 |
|  | MCP server, started for it | 172 |  | 47.9 |
| api, one repository, --jq, 25 ms away | bh | 78.5 | 2.9 | 4.6 |
|  | curl | 88.8 | 35.5 | 13.9 |
|  | curl and jaq | 90.3 | 35.9 | 13.9 |
|  | hub and jaq | 118 | 62.3 | 13.2 |
|  | xh and jaq | 118 | 44.5 | 11.1 |
|  | gh-rs | 121 | 46.8 | 11.7 |
|  | restish and jaq | 129 | 83.8 | 34.0 |
|  | gh | 133 | 92.3 | 44.6 |
| api, 100 pull requests, --jq, 25 ms away | bh | 79.4 | 4.6 | 6.3 |
|  | curl and jaq | 110 | 44.6 | 17.1 |
|  | curl | 114 | 48.1 | 13.9 |
|  | hub and jaq | 134 | 58.5 | 17.1 |
|  | xh and jaq | 147 | 56.4 | 17.1 |
|  | gh | 156 | 119 | 48.1 |
|  | restish and jaq | 198 | 155 | 52.5 |
|  | gh-rs | 565 | 62.8 | 25.4 |
| api --paginate, 10 pages, --jq, 25 ms away | bh | 306 | 9.9 | 5.6 |
|  | hub and jaq | 363 | 102 | 13.2 |
|  | gh | 434 | 200 | 49.2 |
|  | gh-rs | 1442 | 138 | 52.9 |
| pr view, title, state and text, 25 ms away | gitar, its cache | 2.1 | 2.0 | 7.9 |
|  | bh | 76.0 | 2.3 | 4.4 |
|  | gitar | 77.1 | 3.6 | 9.6 |
|  | gcli | 82.5 | 21.9 | 13.9 |
|  | gh-rs | 104 | 5.8 | 10.7 |
|  | hub | 108 | 42.0 | 13.2 |
|  | gh | 118 | 70.7 | 44.7 |
|  | cha | 120 | 22.5 | 13.7 |
|  | octo and jaq | 156 | 161 | 29.9 |
| pr list, 30, 25 ms away | bh | 76.4 | 2.6 | 4.4 |
|  | gitar | 81.1 | 7.0 | 11.5 |
|  | hub | 115 | 52.1 | 14.7 |
|  | gh | 128 | 78.2 | 44.6 |
|  | octo and jaq | 166 | 193 | 29.9 |
|  | gcli | 230 | 26.0 | 14.1 |
|  | gh-rs | 256 | 14.1 | 12.7 |
|  | cha | 771 | 230 | 47.3 |
| pr diff, 300 KB, 25 ms away | bh | 77.9 | 3.1 | 4.7 |
|  | curl | 110 | 32.6 | 13.8 |
|  | gh | 183 | 104 | 45.3 |
|  | gh-rs | 206 | 35.9 | 11.5 |
|  | cha | 260 | 68.9 | 39.4 |
| issue view, with 30 comments, 25 ms away | bh | 76.7 | 2.9 | 4.8 |
|  | gcli | 108 | 23.2 | 13.9 |
|  | gh | 124 | 76.8 | 44.7 |
|  | cha | 225 | 29.9 | 14.7 |
| pr checks, 25 ms away | bh | 76.5 | 2.5 | 4.2 |
|  | gh | 149 | 70.3 | 45.0 |
|  | cha | 323 | 29.4 | 14.1 |
| mcp, one pull request, 25 ms away | MCP server, running | 26.7 |  | 48.0 |
|  | MCP server, started for it | 220 |  | 48.0 |

## Other sizes, two processors

The same with other contents and sizes, which weren't looked at while making bh faster.

| | program | ms | processor, ms | memory, MB |
|---|---|---|---|---|
| api, one repository | bh | 3.5 | 1.9 | 4.3 |
|  | curl | 26.7 | 25.9 | 13.8 |
|  | hub | 39.0 | 41.4 | 13.3 |
|  | gh-rs | 40.9 | 39.2 | 11.1 |
|  | xh | 42.0 | 40.3 | 9.8 |
|  | restish | 45.3 | 50.2 | 34.1 |
|  | gh | 50.8 | 55.4 | 44.9 |
| api, one repository, --jq | bh | 3.3 | 1.9 | 4.6 |
|  | curl | 26.3 | 28.0 | 13.9 |
|  | curl and jaq | 29.1 | 30.0 | 13.9 |
|  | gh-rs | 39.1 | 36.9 | 11.6 |
|  | xh and jaq | 40.6 | 41.6 | 11.0 |
|  | hub and jaq | 40.6 | 44.1 | 13.3 |
|  | restish and jaq | 46.3 | 54.0 | 34.2 |
|  | gh | 52.5 | 58.8 | 44.9 |
| api, 37 pull requests | bh | 3.6 | 2.3 | 4.8 |
|  | curl | 28.6 | 27.7 | 13.8 |
|  | hub | 33.7 | 35.8 | 13.5 |
|  | xh | 35.6 | 34.5 | 10.4 |
|  | gh-rs | 37.4 | 36.2 | 13.7 |
|  | gh | 53.9 | 58.9 | 45.0 |
|  | restish | 58.7 | 68.8 | 40.5 |
| api, 37 pull requests, --jq | bh | 5.2 | 3.0 | 5.2 |
|  | curl and jaq | 34.5 | 37.4 | 13.9 |
|  | curl | 36.2 | 39.0 | 13.9 |
|  | hub and jaq | 42.6 | 46.3 | 13.2 |
|  | xh and jaq | 43.7 | 44.6 | 13.1 |
|  | gh-rs | 49.5 | 47.6 | 16.7 |
|  | restish and jaq | 67.1 | 81.6 | 40.4 |
|  | gh | 69.3 | 78.0 | 46.6 |
| api, 700 pull requests | bh | 15.5 | 13.9 | 6.4 |
|  | curl | 33.0 | 31.9 | 14.0 |
|  | hub | 48.3 | 50.6 | 13.1 |
|  | xh | 52.7 | 52.5 | 18.5 |
|  | gh | 138 | 145 | 44.9 |
|  | gh-rs | 172 | 157 | 65.1 |
|  | restish | 372 | 472 | 198.5 |
| api, 700 pull requests, --jq | bh | 17.7 | 16.5 | 15.1 |
|  | curl and jaq | 95.9 | 111 | 55.0 |
|  | xh and jaq | 126 | 131 | 55.1 |
|  | hub and jaq | 126 | 143 | 55.0 |
|  | curl | 134 | 148 | 37.5 |
|  | gh | 243 | 279 | 78.1 |
|  | gh-rs | 248 | 242 | 108.5 |
|  | restish and jaq | 454 | 574 | 195.5 |
| api --paginate, 7 pages, --jq | bh | 11.7 | 6.3 | 4.9 |
|  | hub and jaq | 68.6 | 76.5 | 13.2 |
|  | gh-rs | 78.2 | 71.2 | 22.9 |
|  | gh | 97.1 | 106 | 47.3 |
| pr view, title, state and text | gitar, its cache | 2.7 | 2.3 | 7.8 |
|  | bh | 3.4 | 1.9 | 4.4 |
|  | gitar | 5.1 | 3.3 | 9.5 |
|  | gh-rs | 8.6 | 7.0 | 10.6 |
|  | cha | 24.5 | 23.0 | 13.7 |
|  | gcli | 26.1 | 25.4 | 13.9 |
|  | hub | 37.3 | 38.7 | 13.3 |
|  | gh | 49.3 | 54.2 | 45.1 |
|  | octo and jaq | 99.3 | 133 | 32.0 |
| pr list, 12 | bh | 4.4 | 2.5 | 4.4 |
|  | gitar | 10.1 | 8.2 | 11.5 |
|  | gh-rs | 14.8 | 12.1 | 11.7 |
|  | gcli | 30.2 | 29.6 | 14.1 |
|  | hub | 41.2 | 44.1 | 13.7 |
|  | gh | 55.3 | 63.7 | 45.2 |
|  | octo and jaq | 111 | 154 | 31.9 |
|  | cha | 229 | 227 | 47.2 |
| pr diff, 500 KB | bh | 5.9 | 2.9 | 4.9 |
|  | curl | 32.7 | 31.1 | 13.8 |
|  | gh-rs | 37.9 | 35.5 | 12.0 |
|  | gh | 61.0 | 66.0 | 46.1 |
|  | cha | 105 | 102 | 57.0 |
| issue view, with 12 comments | bh | 4.2 | 2.4 | 4.6 |
|  | gcli | 29.0 | 27.4 | 13.9 |
|  | cha | 34.9 | 29.8 | 13.8 |
|  | gh | 57.5 | 64.4 | 45.3 |
| pr checks | bh | 3.2 | 1.9 | 4.2 |
|  | cha | 29.7 | 26.3 | 13.9 |
|  | gh | 49.3 | 55.6 | 46.0 |
| --version | bh | 0.8 | 0.7 | 2.2 |
|  | xh | 1.1 | 1.0 | 4.9 |
|  | cha | 1.3 | 1.2 | 5.0 |
|  | gh-rs | 1.4 | 1.3 | 5.7 |
|  | gitar | 1.5 | 1.4 | 5.6 |
|  | hub | 4.0 | 4.5 | 7.6 |
|  | gcli | 4.7 | 4.7 | 10.1 |
|  | curl | 5.3 | 5.2 | 11.8 |
|  | restish | 22.4 | 25.5 | 29.8 |
|  | gh | 32.6 | 38.2 | 40.4 |
|  | github-mcp-server | 55.4 | 66.0 | 35.2 |
|  | octo | 68.0 | 93.5 | 28.3 |
| handed over to gh | bh | 0.8 | 0.7 | 2.2 |
|  | gh | 35.0 | 40.7 | 40.0 |
| mcp, one pull request | MCP server, running | 1.0 |  | 47.0 |
|  | MCP server, started for it | 137 |  | 47.0 |
| api, one repository, --jq, 60 ms away | bh | 185 | 2.5 | 4.6 |
|  | curl and jaq | 195 | 33.4 | 13.8 |
|  | curl | 195 | 32.0 | 13.8 |
|  | hub and jaq | 220 | 56.1 | 13.3 |
|  | gh-rs | 221 | 38.5 | 11.7 |
|  | xh and jaq | 223 | 44.4 | 11.0 |
|  | restish and jaq | 224 | 49.8 | 34.2 |
|  | gh | 238 | 65.3 | 44.8 |
| api, 37 pull requests, --jq, 60 ms away | bh | 187 | 3.8 | 5.2 |
|  | curl and jaq | 207 | 48.5 | 13.9 |
|  | curl | 213 | 60.5 | 13.8 |
|  | xh and jaq | 234 | 55.0 | 13.1 |
|  | hub and jaq | 237 | 67.1 | 13.3 |
|  | restish and jaq | 260 | 98.3 | 40.7 |
|  | gh | 266 | 98.6 | 46.4 |
|  | gh-rs | 657 | 53.6 | 16.6 |
| api --paginate, 7 pages, --jq, 60 ms away | bh | 554 | 6.3 | 4.9 |
|  | hub and jaq | 623 | 91.1 | 13.4 |
|  | gh | 652 | 123 | 47.1 |
|  | gh-rs | 1110 | 79.2 | 23.2 |
| pr view, title, state and text, 60 ms away | gitar, its cache | 2.6 | 2.6 | 7.8 |
|  | bh | 187 | 3.5 | 4.4 |
|  | gitar | 188 | 4.3 | 9.5 |
|  | gcli | 196 | 31.2 | 14.0 |
|  | hub | 232 | 61.6 | 13.2 |
|  | gh | 246 | 72.5 | 44.9 |
|  | gh-rs | 258 | 13.8 | 10.7 |
|  | cha | 275 | 32.0 | 13.7 |
|  | octo and jaq | 307 | 177 | 31.7 |
| pr list, 12, 60 ms away | bh | 188 | 3.4 | 4.4 |
|  | gitar | 197 | 12.1 | 11.4 |
|  | hub | 270 | 119 | 13.5 |
|  | gh | 285 | 115 | 45.4 |
|  | octo and jaq | 356 | 238 | 33.2 |
|  | gh-rs | 384 | 18.2 | 11.4 |
|  | gcli | 570 | 44.7 | 14.1 |
|  | cha | 1699 | 299 | 47.2 |
| pr diff, 500 KB, 60 ms away | bh | 189 | 3.7 | 4.9 |
|  | curl | 288 | 81.8 | 13.8 |
|  | gh | 401 | 132 | 45.9 |
|  | gh-rs | 723 | 49.0 | 12.1 |
|  | cha | 830 | 158 | 57.1 |
| issue view, with 12 comments, 60 ms away | bh | 193 | 5.4 | 4.6 |
|  | gcli | 264 | 36.8 | 13.9 |
|  | gh | 318 | 177 | 44.8 |
|  | cha | 551 | 61.8 | 13.7 |
| pr checks, 60 ms away | bh | 187 | 3.6 | 4.2 |
|  | gh | 353 | 137 | 46.1 |
|  | cha | 794 | 50.7 | 13.8 |
| mcp, one pull request, 60 ms away | MCP server, running | 64.3 |  | 47.7 |
|  | MCP server, started for it | 418 |  | 47.7 |
<!-- /numbers -->

## How it was measured

Every call starts a program, sends its question and prints the answer. The programs take turns on the test machine, 16 threads of an AMD EPYC (family 26, model 2), on 24 December 2026, and the numbers are medians. The server is a stand-in on the same machine that speaks real TLS and sends compressed replies shaped like GitHub's from memory. In the rows that say so it is put 25 or 60 ms away. GitHub itself takes another 300 to 450 ms for each request, whoever asks. Memory is the peak of the largest process. Two runs of the same build differ by about 10% on calls under 10 ms, and more when the machine is restless, so less than 10% counts as level. Only times from one run are put side by side.

The row "read a setting" is new. It is `gh config get git_protocol`, which bh used to pass on and which stood for all such calls in "handed over to gh". bh answers it itself now, so that row has a call that is really passed on, `gh config list`. It can only be lost: bh has to start before it can hand over, which takes about half a millisecond.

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

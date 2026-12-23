# Numbers

Measured with `bench/run.sh --rivals` and `bench/run.sh --rivals --second`, which fetch and build the other clients first (`bench/rivals.sh` says what that needs); `bench/publish.py` writes them here and draws the README's picture. bench/results has the files, also those of the comparison between versions of bh.

<!-- numbers -->
Fastest in 28 of 44 tests, tied in 12, behind in 4. Least memory in 22 of 44 tests, tied in 16, behind in 6.

Behind in time: pr view, title, state and text, 1.4x behind gitar; handed over to gh, 1.1x behind gh; pr view, title, state and text (second set), 1.3x behind gitar; handed over to gh (second set), 2% behind gh.

Behind in memory: api, one repository, 1.1x behind xh; api, 100 pull requests, 1.1x behind xh; handed over to gh, 1% behind gh; api, one repository (second set), 1.1x behind xh; api, 37 pull requests (second set), 1.1x behind xh; handed over to gh (second set), 1% behind gh.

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
| bh | 2.36 |
| jaq | 4.41 |
| cha | 5.72 |
| hub | 9.81 |
| gitar | 10.61 |
| xh | 11.16 |
| octo | 11.95 |
| gh-rs | 13.95 |
| github-mcp-server | 30.90 |
| restish | 33.54 |
| gh | 41.72 |

## Every row

| | program | ms | processor, ms | memory, MB |
|---|---|---|---|---|
| api, one repository | bh | 5.4 | 4.6 | 9.3 |
|  | curl | 24.1 | 23.6 | 13.5 |
|  | gh-rs | 29.4 | 28.5 | 10.0 |
|  | xh | 29.8 | 28.9 | 8.4 |
|  | hub | 32.4 | 37.7 | 13.1 |
|  | restish | 33.2 | 55.3 | 31.8 |
|  | gh | 44.9 | 66.7 | 44.5 |
| api, one repository, --jq | bh | 5.8 | 5.2 | 9.5 |
|  | curl and jaq | 20.2 | 22.1 | 13.5 |
|  | curl | 20.8 | 22.7 | 13.5 |
|  | gh-rs | 28.9 | 27.9 | 10.5 |
|  | xh and jaq | 29.8 | 32.6 | 10.2 |
|  | restish and jaq | 31.1 | 56.4 | 32.2 |
|  | hub and jaq | 31.6 | 39.4 | 12.9 |
|  | gh | 40.2 | 62.7 | 45.0 |
| api, 100 pull requests | bh | 6.3 | 5.6 | 10.8 |
|  | curl | 21.4 | 20.8 | 13.7 |
|  | hub | 32.6 | 37.3 | 13.0 |
|  | gh-rs | 39.6 | 38.9 | 17.4 |
|  | xh | 39.8 | 39.1 | 9.7 |
|  | gh | 55.4 | 77.7 | 44.8 |
|  | restish | 77.9 | 140 | 49.7 |
| api, 100 pull requests, --jq | bh | 6.6 | 5.8 | 10.9 |
|  | curl and jaq | 28.4 | 32.9 | 16.2 |
|  | curl | 33.2 | 36.8 | 13.8 |
|  | xh and jaq | 38.8 | 41.2 | 16.3 |
|  | hub and jaq | 40.0 | 50.5 | 16.2 |
|  | gh-rs | 50.5 | 49.7 | 24.3 |
|  | gh | 74.2 | 98.6 | 48.5 |
|  | restish and jaq | 84.1 | 152 | 50.4 |
| api, 1000 pull requests | bh | 16.1 | 15.3 | 12.7 |
|  | curl | 29.5 | 28.9 | 13.7 |
|  | xh | 41.7 | 42.0 | 20.6 |
|  | hub | 45.0 | 49.4 | 13.1 |
|  | gh | 131 | 155 | 44.8 |
|  | gh-rs | 158 | 157 | 83.8 |
|  | restish | 406 | 667 | 219.9 |
| api, 1000 pull requests, --jq | bh | 22.5 | 21.6 | 23.8 |
|  | curl and jaq | 116 | 132 | 72.3 |
|  | hub and jaq | 118 | 145 | 72.2 |
|  | curl | 139 | 154 | 52.2 |
|  | xh and jaq | 142 | 149 | 72.2 |
|  | gh | 262 | 361 | 92.1 |
|  | gh-rs | 263 | 262 | 149.0 |
|  | restish and jaq | 468 | 755 | 220.7 |
| api --paginate, 10 pages, --jq | bh | 10.0 | 8.4 | 9.9 |
|  | hub and jaq | 52.9 | 67.8 | 13.2 |
|  | gh-rs | 108 | 106 | 51.7 |
|  | gh | 109 | 153 | 49.7 |
| pr view, title, state and text | gitar, its cache | 2.1 | 2.0 | 7.4 |
|  | gitar | 4.0 | 3.1 | 9.2 |
|  | bh | 5.4 | 4.7 | 9.6 |
|  | gh-rs | 6.7 | 5.8 | 9.7 |
|  | gcli | 19.9 | 19.4 | 14.0 |
|  | cha | 20.2 | 19.5 | 13.2 |
|  | hub | 30.4 | 36.2 | 13.0 |
|  | gh | 38.9 | 61.3 | 44.7 |
|  | octo and jaq | 78.9 | 180 | 28.4 |
| pr list, 30 | bh | 5.9 | 5.3 | 9.5 |
|  | gitar | 6.2 | 5.5 | 11.3 |
|  | gh-rs | 10.6 | 9.5 | 11.9 |
|  | gcli | 21.8 | 21.2 | 14.2 |
|  | hub | 32.8 | 40.1 | 14.3 |
|  | gh | 40.9 | 59.7 | 44.8 |
|  | octo and jaq | 81.3 | 172 | 28.3 |
|  | cha | 188 | 187 | 46.7 |
| pr diff, 300 KB | bh | 5.1 | 4.4 | 9.8 |
|  | curl | 20.5 | 20.2 | 13.7 |
|  | gh-rs | 27.5 | 26.5 | 10.5 |
|  | gh | 42.0 | 61.9 | 45.1 |
|  | cha | 56.1 | 55.4 | 38.4 |
| issue view, with 30 comments | bh | 5.0 | 4.3 | 9.7 |
|  | gcli | 19.5 | 19.0 | 14.0 |
|  | cha | 26.2 | 24.4 | 14.3 |
|  | gh | 41.5 | 64.5 | 44.8 |
| pr checks | bh | 4.9 | 4.2 | 9.4 |
|  | cha | 24.6 | 22.4 | 13.5 |
|  | gh | 41.0 | 61.4 | 45.2 |
| --version | bh | 0.8 | 0.8 | 2.9 |
|  | xh | 1.1 | 1.0 | 3.9 |
|  | cha | 1.2 | 1.2 | 4.2 |
|  | gh-rs | 1.3 | 1.2 | 4.7 |
|  | gitar | 1.4 | 1.3 | 5.1 |
|  | hub | 3.0 | 3.6 | 6.9 |
|  | gcli | 4.4 | 4.3 | 10.2 |
|  | curl | 4.7 | 4.7 | 11.7 |
|  | restish | 17.4 | 29.4 | 26.4 |
|  | gh | 23.2 | 41.7 | 39.8 |
|  | github-mcp-server | 42.1 | 82.2 | 32.3 |
|  | octo | 49.0 | 121 | 25.0 |
| handed over to gh | gh | 22.9 | 40.5 | 39.8 |
|  | bh | 24.2 | 41.7 | 40.0 |
| mcp, one pull request | MCP server, running | 0.8 |  | 46.5 |
|  | MCP server, started for it | 97.6 |  | 46.5 |
| api, one repository, --jq, 25 ms away | bh | 76.4 | 5.0 | 9.5 |
|  | curl and jaq | 82.9 | 23.6 | 13.6 |
|  | curl | 83.1 | 24.0 | 13.5 |
|  | xh and jaq | 105 | 33.3 | 10.2 |
|  | hub and jaq | 106 | 42.2 | 13.1 |
|  | restish and jaq | 109 | 60.0 | 31.8 |
|  | gh-rs | 113 | 40.0 | 10.5 |
|  | gh | 116 | 66.1 | 44.8 |
| api, 100 pull requests, --jq, 25 ms away | bh | 102 | 6.6 | 11.0 |
|  | curl and jaq | 107 | 38.1 | 16.3 |
|  | curl | 108 | 36.2 | 13.8 |
|  | hub and jaq | 131 | 52.4 | 16.2 |
|  | gh | 134 | 98.3 | 48.0 |
|  | xh and jaq | 134 | 43.1 | 16.2 |
|  | restish and jaq | 170 | 148 | 49.8 |
|  | gh-rs | 563 | 58.6 | 24.3 |
| api --paginate, 10 pages, --jq, 25 ms away | bh | 304 | 12.0 | 10.0 |
|  | hub and jaq | 359 | 97.5 | 13.2 |
|  | gh | 413 | 178 | 50.1 |
|  | gh-rs | 1361 | 125 | 51.9 |
| pr view, title, state and text, 25 ms away | gitar, its cache | 2.6 | 2.5 | 7.5 |
|  | gitar | 76.8 | 3.4 | 9.2 |
|  | bh | 77.1 | 5.3 | 9.6 |
|  | gcli | 81.6 | 20.3 | 14.0 |
|  | hub | 103 | 37.3 | 13.2 |
|  | gh-rs | 105 | 7.8 | 9.6 |
|  | gh | 114 | 64.7 | 45.0 |
|  | cha | 118 | 21.1 | 13.3 |
|  | octo and jaq | 159 | 172 | 28.1 |
| pr list, 30, 25 ms away | bh | 75.6 | 5.2 | 9.6 |
|  | gitar | 79.5 | 6.4 | 11.2 |
|  | hub | 113 | 48.6 | 14.6 |
|  | gh | 121 | 72.2 | 44.8 |
|  | octo and jaq | 156 | 190 | 28.7 |
|  | gcli | 228 | 23.4 | 14.2 |
|  | gh-rs | 255 | 13.7 | 12.0 |
|  | cha | 629 | 200 | 46.7 |
| pr diff, 300 KB, 25 ms away | bh | 101 | 6.3 | 9.9 |
|  | curl | 108 | 29.1 | 13.7 |
|  | gh | 166 | 72.9 | 45.1 |
|  | gh-rs | 197 | 27.8 | 10.6 |
|  | cha | 249 | 61.3 | 38.4 |
| issue view, with 30 comments, 25 ms away | bh | 78.4 | 7.5 | 9.7 |
|  | gcli | 109 | 23.9 | 14.0 |
|  | gh | 126 | 84.3 | 44.8 |
|  | cha | 231 | 36.2 | 14.2 |
| pr checks, 25 ms away | bh | 77.8 | 6.8 | 9.5 |
|  | gh | 153 | 83.9 | 45.3 |
|  | cha | 329 | 35.8 | 13.5 |
| mcp, one pull request, 25 ms away | MCP server, running | 26.2 |  | 46.2 |
|  | MCP server, started for it | 191 |  | 46.2 |

## Other sizes, two processors

The same with other contents and sizes, which weren't looked at while making bh faster.

| | program | ms | processor, ms | memory, MB |
|---|---|---|---|---|
| api, one repository | bh | 5.6 | 4.4 | 9.3 |
|  | curl | 24.2 | 23.6 | 13.6 |
|  | gh-rs | 32.0 | 30.8 | 10.1 |
|  | hub | 35.8 | 37.6 | 13.3 |
|  | restish | 36.2 | 42.6 | 32.1 |
|  | xh | 43.8 | 42.7 | 8.4 |
|  | gh | 48.9 | 55.6 | 44.9 |
| api, one repository, --jq | bh | 5.7 | 5.0 | 9.5 |
|  | curl | 30.2 | 31.1 | 13.7 |
|  | curl and jaq | 30.2 | 32.2 | 13.7 |
|  | xh and jaq | 32.3 | 33.2 | 10.2 |
|  | gh-rs | 34.7 | 33.5 | 10.6 |
|  | restish and jaq | 37.1 | 42.5 | 32.3 |
|  | hub and jaq | 37.5 | 40.6 | 13.3 |
|  | gh | 48.2 | 52.8 | 45.2 |
| api, 37 pull requests | bh | 6.9 | 6.0 | 9.8 |
|  | curl | 26.9 | 26.4 | 13.6 |
|  | xh | 33.0 | 32.2 | 8.8 |
|  | hub | 34.5 | 35.7 | 13.3 |
|  | gh-rs | 46.3 | 45.2 | 12.6 |
|  | gh | 48.4 | 53.6 | 45.5 |
|  | restish | 62.1 | 70.8 | 38.5 |
| api, 37 pull requests, --jq | bh | 5.5 | 4.5 | 10.1 |
|  | curl and jaq | 24.9 | 27.4 | 13.7 |
|  | curl | 27.1 | 30.0 | 13.6 |
|  | xh and jaq | 34.0 | 35.2 | 12.2 |
|  | hub and jaq | 35.1 | 38.8 | 13.2 |
|  | gh-rs | 36.3 | 35.5 | 15.5 |
|  | gh | 45.5 | 51.0 | 46.6 |
|  | restish and jaq | 56.2 | 66.2 | 38.7 |
| api, 700 pull requests | bh | 13.9 | 13.0 | 12.5 |
|  | curl | 27.1 | 26.7 | 13.6 |
|  | hub | 34.7 | 35.2 | 13.3 |
|  | xh | 40.2 | 39.6 | 16.9 |
|  | gh | 103 | 107 | 45.2 |
|  | gh-rs | 114 | 113 | 64.1 |
|  | restish | 307 | 393 | 195.6 |
| api, 700 pull requests, --jq | bh | 18.4 | 17.4 | 19.1 |
|  | curl and jaq | 82.2 | 93.0 | 54.2 |
|  | hub and jaq | 88.7 | 100 | 54.2 |
|  | xh and jaq | 103 | 107 | 54.1 |
|  | curl | 103 | 114 | 37.5 |
|  | gh | 201 | 235 | 78.3 |
|  | gh-rs | 208 | 207 | 107.5 |
|  | restish and jaq | 373 | 464 | 187.8 |
| api --paginate, 7 pages, --jq | bh | 6.7 | 5.2 | 9.8 |
|  | hub and jaq | 34.9 | 39.0 | 13.3 |
|  | gh-rs | 46.9 | 44.6 | 22.1 |
|  | gh | 58.7 | 65.3 | 47.0 |
| pr view, title, state and text | gitar, its cache | 1.6 | 1.6 | 7.4 |
|  | gitar | 3.9 | 2.8 | 9.2 |
|  | bh | 5.2 | 4.1 | 9.4 |
|  | gh-rs | 6.2 | 4.8 | 9.7 |
|  | gcli | 19.4 | 18.8 | 14.0 |
|  | cha | 20.7 | 19.7 | 13.2 |
|  | hub | 27.9 | 28.3 | 13.3 |
|  | gh | 38.8 | 41.7 | 45.2 |
|  | octo and jaq | 69.2 | 90.5 | 30.1 |
| pr list, 12 | bh | 4.7 | 3.8 | 9.6 |
|  | gitar | 6.3 | 5.0 | 11.1 |
|  | gh-rs | 7.5 | 6.2 | 10.5 |
|  | gcli | 20.6 | 20.1 | 14.2 |
|  | hub | 27.2 | 26.8 | 13.7 |
|  | gh | 38.5 | 40.7 | 45.2 |
|  | octo and jaq | 74.1 | 98.7 | 29.9 |
|  | cha | 186 | 185 | 46.7 |
| pr diff, 500 KB | bh | 5.0 | 4.3 | 10.2 |
|  | curl | 21.2 | 20.8 | 13.7 |
|  | gh-rs | 27.4 | 26.4 | 11.1 |
|  | gh | 42.1 | 47.9 | 46.2 |
|  | cha | 83.1 | 82.4 | 56.1 |
| issue view, with 12 comments | bh | 4.5 | 3.9 | 9.6 |
|  | gcli | 19.4 | 18.9 | 14.1 |
|  | cha | 20.9 | 19.6 | 13.3 |
|  | gh | 38.0 | 41.7 | 45.7 |
| pr checks | bh | 4.5 | 3.9 | 9.5 |
|  | cha | 23.2 | 21.1 | 13.3 |
|  | gh | 37.1 | 41.5 | 45.7 |
| --version | bh | 0.6 | 0.6 | 2.9 |
|  | xh | 0.9 | 0.9 | 3.9 |
|  | cha | 1.0 | 1.0 | 4.2 |
|  | gh-rs | 1.1 | 1.1 | 4.7 |
|  | gitar | 1.3 | 1.2 | 5.1 |
|  | hub | 2.8 | 3.0 | 6.8 |
|  | gcli | 4.2 | 4.1 | 10.2 |
|  | curl | 4.4 | 4.4 | 11.6 |
|  | restish | 17.6 | 19.7 | 26.9 |
|  | gh | 25.4 | 30.8 | 40.1 |
|  | github-mcp-server | 44.5 | 51.9 | 32.6 |
|  | octo | 49.6 | 67.9 | 25.9 |
| handed over to gh | gh | 23.2 | 26.9 | 40.1 |
|  | bh | 23.7 | 27.1 | 40.1 |
| mcp, one pull request | MCP server, running | 0.5 |  | 43.6 |
|  | MCP server, started for it | 88.4 |  | 43.6 |
| api, one repository, --jq, 60 ms away | bh | 185 | 5.4 | 9.5 |
|  | curl | 191 | 24.0 | 13.5 |
|  | curl and jaq | 193 | 32.7 | 13.6 |
|  | xh and jaq | 211 | 31.6 | 10.2 |
|  | hub and jaq | 214 | 38.7 | 13.4 |
|  | restish and jaq | 221 | 46.9 | 32.1 |
|  | gh-rs | 223 | 41.4 | 10.4 |
|  | gh | 228 | 54.5 | 45.5 |
| api, 37 pull requests, --jq, 60 ms away | bh | 187 | 7.7 | 10.0 |
|  | curl and jaq | 195 | 31.1 | 13.7 |
|  | curl | 197 | 30.7 | 13.8 |
|  | hub and jaq | 223 | 48.6 | 13.3 |
|  | xh and jaq | 225 | 45.5 | 12.2 |
|  | gh | 237 | 63.8 | 46.3 |
|  | restish and jaq | 246 | 79.4 | 39.0 |
|  | gh-rs | 643 | 41.8 | 15.5 |
| api --paginate, 7 pages, --jq, 60 ms away | bh | 554 | 10.4 | 9.7 |
|  | hub and jaq | 584 | 54.9 | 13.2 |
|  | gh | 624 | 88.8 | 47.6 |
|  | gh-rs | 1080 | 63.3 | 22.0 |
| pr view, title, state and text, 60 ms away | gitar, its cache | 2.0 | 1.9 | 7.2 |
|  | bh | 185 | 4.8 | 9.4 |
|  | gitar | 186 | 3.8 | 9.2 |
|  | gcli | 191 | 27.6 | 14.0 |
|  | hub | 210 | 31.9 | 13.2 |
|  | gh | 225 | 52.8 | 45.0 |
|  | gh-rs | 248 | 6.0 | 9.8 |
|  | cha | 263 | 21.9 | 13.2 |
|  | octo and jaq | 269 | 130 | 29.9 |
| pr list, 12, 60 ms away | bh | 185 | 5.8 | 9.6 |
|  | gitar | 188 | 6.0 | 11.4 |
|  | hub | 219 | 41.8 | 13.7 |
|  | gh | 232 | 58.5 | 45.2 |
|  | octo and jaq | 274 | 129 | 30.6 |
|  | gh-rs | 372 | 9.7 | 10.2 |
|  | gcli | 553 | 23.6 | 14.2 |
|  | cha | 1625 | 221 | 46.8 |
| pr diff, 500 KB, 60 ms away | bh | 246 | 6.6 | 10.2 |
|  | curl | 252 | 26.0 | 13.7 |
|  | gh | 356 | 65.6 | 46.4 |
|  | gh-rs | 700 | 38.2 | 11.1 |
|  | cha | 822 | 113 | 56.2 |
| issue view, with 12 comments, 60 ms away | bh | 186 | 6.0 | 9.6 |
|  | gh | 229 | 54.2 | 44.6 |
|  | gcli | 251 | 21.4 | 14.0 |
|  | cha | 507 | 23.7 | 13.4 |
| pr checks, 60 ms away | bh | 185 | 4.9 | 9.5 |
|  | gh | 286 | 50.5 | 46.4 |
|  | cha | 752 | 27.9 | 13.3 |
| mcp, one pull request, 60 ms away | MCP server, running | 61.8 |  | 45.1 |
|  | MCP server, started for it | 279 |  | 45.1 |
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

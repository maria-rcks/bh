"""Runs the same commands through both programs against the made-up GitHub and compares every byte.

    compare.py OURS ORIGINAL [seed] [count] [group]

Output, error text and exit status must be equal. A call we hand to the original is counted, since
its result is the original's by definition. Exit 1 on any difference.
"""
import json, os, random, subprocess, sys, tempfile, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = "assignees author body closed comments createdAt closedAt id labels milestone number reactionGroups state title updatedAt url".split()
PULL = SHARED + "additions autoMergeRequest baseRefName baseRefOid changedFiles closingIssuesReferences commits deletions files fullDatabaseId headRefName headRefOid headRepository headRepositoryOwner isCrossRepository isDraft latestReviews maintainerCanModify mergeable mergeCommit mergedAt mergedBy mergeStateStatus potentialMergeCommit reviewDecision reviewRequests reviews statusCheckRollup".split()
ISSUE = SHARED + "isPinned stateReason closedByPullRequestsReferences issueType parent subIssues subIssuesSummary blockedBy blocking".split()
CHECK = "name state startedAt completedAt link bucket event workflow description".split()
JQ_PULL = [".title", ".body", ".number", ".labels|map(.name)|join(\",\")", ".comments|length", ".comments[]|\"\\(.author.login): \\(.body)\"", "[.statusCheckRollup[]?|select(.conclusion!=\"SUCCESS\")|.name]", "{number,state,a:.author.login}", ".mergeable, .headRefOid", ".reviews[-1].state", "[.files[].path]", ".additions+.deletions", "."]
JQ_LIST = [".[].number", "length", ".[]|[.number,.title]|@tsv", "map(select(.isDraft|not))|length", ".[0]", "[.[]|{number,title}]", ".[]|\"\\(.number) \\(.author.login)\"", "group_by(.state)|map({s:.[0].state,n:length})"]
JQ_API = [".name", ".id", ".items|length", ".items[0]", ".user.login", ".body", ".commit.message|split(\"\\n\")[0]", ".content|@base64d", "keys", ".", ".missing", "[.items[]|strings]", "{id,name}", ".id, .name", ".nope.x", ".items[0].x"]


def repo(r): return "o%d/r-%d" % (r.randrange(3), r.randrange(3))
def flag_repo(r, x): return r.choice([["-R", x], ["--repo", x], ["--repo=" + x], ["-R" + x]])
def pick(r, xs): return ",".join(r.sample(xs, r.choice([1, 2, 3, 5, 8, len(xs)])))


DOCS = ["{repository(owner:\"o\",name:\"r\"){pullRequest(number:%d){title body labels(first:5){nodes{name}}}}}", "query($o:String!,$n:Int!){repository(owner:$o,name:\"r\"){it:pullRequest(number:$n){...P}}} fragment P on PullRequest{number title author{login}comments(first:3){nodes{body}pageInfo{hasNextPage endCursor}}}",
        "query Q ( $n : Int = 7 ) { # note: a mutation {\n  repository(owner: \"o\", name: \"r\") { pullRequest(number: $n) { state ... on PullRequest { isDraft } statusCheckRollup: commits(last: 1) { nodes { commit { statusCheckRollup { contexts(first: 4) { nodes { __typename } } } } } } } }\n}",
        "{ nope }", "{ broken(", "", "mutation{addStar(input:{starrableId:\"x\"}){clientMutationId}}", "query{a} mutation M{b}", "subscription{x}", "{repository(owner:\"o\",name:\"r\"){pullRequest(number:900001){title}}}", "query{__type(name:\"WorkflowRun\"){fields{name}}}"]


def graph(r, n):
    q = r.choice(DOCS[:3] * 3 + DOCS); q = q.replace("%d", str(n))
    c = ["api", "graphql", r.choice(["-f", "-f", "-F", "--raw-field"]), "query=" + q]
    if "$o" in q or r.random() < .1: c += ["-f", "o=" + r.choice(["o1", "<o>&"])]
    if "$n" in q and r.random() < .8 or r.random() < .1: c += [r.choice(["-F"] * 5 + ["-f"]), "n=" + r.choice([str(n), "+%d" % n, "null", "true", "x y"] if r.random() < .3 else [str(n)])]
    if r.random() < .05: c += ["-F", r.choice(["n=1", "a[b]=1", "novalue", "x=@/etc/hostname", "y={owner}", "operationName=Q", "z=99999999999999999999"])]
    if r.random() < .5: c += [r.choice(["-q", "--jq"]), r.choice([".data.repository", ".data.repository.pullRequest.title", ".data|keys", ".data.repository.it.comments.nodes[]|.body", ".errors", "."])]
    return c + (["--silent"] if r.random() < .03 else [])


def one(r, group):
    x, n = repo(r), r.randrange(1, 400)
    if r.random() < .02: n = 900000 + n
    g = group or r.choice(["pr", "pr", "issue", "list", "checks", "diff", "api", "api", "graph", "graph"])
    if g in ("pr", "issue"):
        fields = PULL if g == "pr" else ISSUE
        at = [str(n)] + flag_repo(r, x) if r.random() < .8 else ["https://github.com/%s/%s/%d" % (x, "pull" if g == "pr" or r.random() < .5 else "issues", n)] if r.random() < .8 else ["#%d" % n] + flag_repo(r, x)
        c = [g, "view"] + at
        if r.random() < .35:
            j = r.choice(JQ_PULL if g == "pr" else JQ_PULL[:7:1])
            need = [f for f in fields if f in j] or ["number", "state", "author"]
            return c + ["--json", ",".join(dict.fromkeys(need + ["number", "state", "author", "comments"])), r.choice(["-q", "--jq"]), j]
        return c + ["--json", pick(r, fields)]
    if g == "list":
        c = ["pr", "list"] + flag_repo(r, x) + ["--json", pick(r, PULL)]
        if r.random() < .3: c = ["pr", "list"] + flag_repo(r, x) + ["--json", "number,title,state,author,isDraft", "--jq", r.choice(JQ_LIST)]
        if r.random() < .7: c += [r.choice(["-L", "--limit"]), str(r.choice([1, 5, 10, 30, 99, 100, 101, 150, 250]))]
        if r.random() < .6: c += ["--state", r.choice(["open", "closed", "merged", "all", "OPEN"])]
        for f, vs in (("--search", ["fix in:title", "is:merged foo", "author:x OR author:y", "head:a/b", "merged:>2026-01-01", "sha1 sort:updated-desc", 'says "is:open"']), ("--author", ["@me", "ada", "app/bot"]), ("--label", ["bug", "help wanted", "a,b"]), ("--head", ["fix/a"]), ("--base", ["main", "rel 1"]), ("--assignee", ["ada"])):
            if r.random() < .15: c += [f, r.choice(vs)]
        return c + (["--draft"] if r.random() < .08 else [])
    if g == "graph": return graph(r, n)
    if g == "checks":
        c = ["pr", "checks", str(n)] + flag_repo(r, x)
        if r.random() < .3: c.append("--required")
        if r.random() < .4: c += ["--json", pick(r, CHECK)]
        return c
    if g == "diff":
        c = ["pr", "diff", str(n)] + flag_repo(r, x)
        return c + r.choice([[], [], ["--name-only"], ["--patch"], ["--name-only", "--patch"], ["--color", "never"], ["--allow-escape-sequences"]])
    k = r.randrange(10)
    jq = lambda js: r.choice([[], [r.choice(["-q", "--jq"]), r.choice(js)]])
    if k < 5: return ["api", r.choice(["", "/"]) + "repos/%s/%s" % (x, r.choice(["pulls/%d" % n, "pulls/%d/files?per_page=5" % n, "pulls/%dx" % n, "commits/abc%d?x=1&y=a%%20b" % n, "contents/a/b.ts?ref=main", "issues/%d/comments" % n, ""]).rstrip("/"))] + jq(JQ_API)
    if k == 5: return ["api", "fake/any/%d" % n] + jq([".", ".id", ".[0]", "..|strings", "length", "type", "tostring"])
    if k == 6: return ["api", "fake/" + r.choice(["204", "text", "esc", "bin", "empty", "broken", "badutf", "moved?%d" % n, "scope", "html"])] + jq([".", ".a"])
    if k == 7: return ["api", "fake/status/%d?%d" % (r.choice([400, 403, 404, 409, 410, 422, 500, 503]), n)] + jq([".", ".message"]) + (["--silent"] if r.random() < .1 else [])
    c = ["api", "--paginate", "fake/pages/%d%s" % (r.choice([0, 1, 5, 100, 101, 250]), r.choice(["", "?per_page=50", "?wrap=1", "?per_page=7"]))]
    return c + r.choice([[], ["--slurp"], ["--jq", ".[].n"], ["--jq", "length"], ["--jq", ".[]|\"\\(.n) \\(.t)\""], ["-H", "Accept: application/vnd.github+json"], ["--silent"]])


def main():
    ours, original = map(os.path.abspath, sys.argv[1:3])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    count = int(sys.argv[4]) if len(sys.argv) > 4 else 1500
    group = sys.argv[5] if len(sys.argv) > 5 else None
    r = random.Random(seed)
    cases = [one(r, group) for _ in range(count)]
    d = tempfile.mkdtemp(prefix="gh-compare-")
    sock, conf, handed = d + "/s", d + "/conf", d + "/handed"
    os.makedirs(conf); os.makedirs(handed)
    open(conf + "/config.yml", "w").write("version: 1\ngit_protocol: https\naliases:\n    co: pr checkout\nhttp_unix_socket: %s\n" % sock)
    open(conf + "/hosts.yml", "w").write("github.com:\n    git_protocol: https\n    oauth_token: gho_madeup\n    user: ada\n    users:\n        ada:\n            oauth_token: gho_madeup\n")
    # Marks each call that was handed over, then runs the original.
    __import__("shutil").copy(os.environ["MARK"], d + "/original")
    log = open(d + "/fake.log", "w")
    # With TLS=1 a server set up by with_tls.sh answers as api.github.com.
    tls = os.environ.get("TLS") == "1"
    if tls: open(conf + "/config.yml", "w").write("version: 1\n")
    os.environ["EVENTS"] = os.environ.get("EVENTS") or ["200", "200", "404", "403", "500"][seed % 5]
    fake = subprocess.Popen(["sleep", "300"] if tls else [sys.executable, HERE + "/fake_github.py", sock], stderr=log)
    while not tls and not os.path.exists(sock): time.sleep(.02)
    env = {"HOME": d, "PATH": "/usr/bin:/bin", "GH_CONFIG_DIR": conf, "XDG_CACHE_HOME": d + "/cache", "XDG_STATE_HOME": d + "/state", "DO_NOT_TRACK": "true", "GH_NO_UPDATE_NOTIFIER": "1", "BLOOD_GH_ORIGINAL": d + "/original", "TARGET": original}

    def ask(i):
        out = []
        mark = "%s/%d" % (handed, i)
        for prog in (ours, original):
            who = {} if i % 3 else {"AI_AGENT": "some-agent"}
            try: p = subprocess.run([prog] + cases[i], env=dict(env, HANDED=mark, **who), capture_output=True, stdin=subprocess.DEVNULL, timeout=8)
            except subprocess.TimeoutExpired: out.append(("hung", b"", b"")); continue
            out.append((p.returncode, p.stdout, p.stderr))
        return out, os.path.exists(mark)

    try:
        with ThreadPoolExecutor(int(os.environ.get("JOBS", "14"))) as ex: got = list(ex.map(ask, range(count)))
    finally: fake.kill()
    own, over, bad = Counter(), Counter(), 0
    for c, ((a, b), h) in zip(cases, got):
        k = " ".join(c[:2]) if c[0] != "api" else "api graphql" if c[1] == "graphql" else "api rest"
        (over if h else own)[k] += 1
        if h and os.environ.get("SHOW_HANDED"): print("handed over", c, b[0], b[2][:100])
        if a == b: continue
        bad += 1
        if bad > 12: continue
        print("DIFF", json.dumps(c, ensure_ascii=False))
        for what, p, q in zip(("exit", "out", "err"), a, b):
            if p == q: continue
            if what == "exit": print("  exit ours", p, "gh", q); continue
            at = next((i for i in range(min(len(p), len(q))) if p[i] != q[i]), min(len(p), len(q)))
            print("  %s at %d of %d/%d\n    ours %r\n    gh   %r" % (what, at, len(p), len(q), p[max(0, at - 60):at + 90], q[max(0, at - 60):at + 90]))
    log.close()
    for l in list(dict.fromkeys(open(d + "/fake.log").read().split("\n")))[:6]:
        if l: print("fake github said:", l[:400])
    for k in sorted(own | over): print("%-13s %5d here, %4d handed over" % (k, own[k], over[k]))
    print("%d of %d equal, %d different (seed %d)" % (count - bad, count, bad, seed))
    sys.exit(bad > 0)


main()

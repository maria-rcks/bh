"""Runs the same commands through both programs against the made-up GitHub and compares every byte.

    compare.py OURS ORIGINAL [seed] [count] [group]

Output, error text and exit status must be equal. A call we hand to the original is counted, since
its result is the original's by definition. Exit 1 on any difference.
"""
import json, os, random, re, subprocess, sys, tempfile, time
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


def headed(r, c): return c + ["-H", r.choice(["Accept: ", "accept:application/vnd.github.raw+json", "Accept:", "Accept: */*", "X-A: b", "Accept"])] if r.random() < .06 else c


def asked(r, n):
    """A GET whose query is given as fields."""
    vals = ["repo:o1/r-2 is:pr is:open fix", "a&b=c d", "é☃ 😀", "100%", "x+y/z?", "~-_.", "'q' \"w\" <b>", "", "5", "+7", "-0", "007", "true", "false", "null", "1.5", "9" * 30, "@nofile", "{owner}/x", ":repo", "a\nb", "*()!$,;:@#[]"]
    c = ["api"] + r.choice([["-X", "GET"], ["-XGET"], ["--method", "GET"], ["--method=GET"], ["-X", "get"], ["-X=GET"]]) + [r.choice(["search/issues", "/search/code", "repos/o/r/pulls/%d" % n, "fake/pages/%d" % (n % 260), "fake/any/%d?z=1" % n, "fake/any/%d" % n, "fake/moved", "fake/any/1?"])]
    for k in r.sample(["q", "per_page", "sort", "order", "page", "a b", "é", "Q", "_x", "k[]", "k[a]", "z"], r.choice([0, 1, 1, 2, 2, 3, 5])):
        v = r.choice(["1", "2", "7", "100"]) if k in ("per_page", "page") else r.choice(vals); c += [r.choice(["-f", "-f", "-F", "--raw-field", "--field"]), k + "=" + v]
    if r.random() < .05: c += ["-f", r.choice(["novalue", "q=twice", "=x", "x[=1"])]
    if r.random() < .25: c.insert(1, "--paginate")
    if r.random() < .05: c[1:3] = r.choice([["-X", "HEAD"], ["-X", "POST"], []])
    return c


RUN = "name displayTitle headBranch headSha createdAt updatedAt startedAt attempt status conclusion event number databaseId workflowDatabaseId workflowName url".split()
FOUND = "assignees author authorAssociation body closedAt commentsCount createdAt id isLocked isPullRequest labels number repository state title updatedAt url".split()


def run(r, x):
    if r.random() < .4:
        n = r.randrange(300); job = str(5 * 10**10 + n * 1000 + r.randrange(3)); at = r.choice([[str(10**10 + n)], [str(10**10 + n)], ["--job", job], ["-j", job], [str(10**10 + 5), "--job=" + job]])
        return ["run", "view"] + at + flag_repo(r, x) + [r.choice(["--log", "--log-failed"])] + r.choice([[], [], [], ["--exit-status"], ["--log"], ["-v"], ["--attempt", "1"], ["--json", "jobs"]])
    if r.random() < .45:
        c = ["run", "view", str(10**10 + r.randrange(300))] + flag_repo(r, x) + ["--json", pick(r, RUN + ["jobs"])]
        if r.random() < .4: c = c[:-1] + ["status,conclusion,jobs", r.choice(["-q", "--jq"]), r.choice([".status", ".jobs[]|select(.conclusion==\"failure\")|.name", "[.jobs[].steps[]?.name]", ".jobs|length", ".conclusion // .status"])]
        return c
    c = ["run", r.choice(["list", "list", "ls"])] + flag_repo(r, x) + ["--json", pick(r, RUN)]
    if r.random() < .5: c += [r.choice(["-L", "--limit"]), str(r.choice([1, 3, 20, 99, 100, 101, 150, 300]))]
    if r.random() < .4: c += [r.choice(["-w", "--workflow"]), r.choice(["CI", "ci", "CI 3", "Release", "nothing", "w1.yml", "W2.YAML", "w3.yml", "100", "103", "999", "a, b", "Déploy", "+5", ""])]
    for f, vs in (("--branch", ["main", "a/b c", ""]), ("--status", ["success", "in_progress", "Success", "odd"]), ("--event", ["push"]), ("--user", ["ada"]), ("--commit", ["abc"]), ("--created", [">=2026-01-01", "2026-01-01..2026-02-01"])):
        if r.random() < .15: c += [f, r.choice(vs)]
    if r.random() < .2: c += ["--all"]
    if r.random() < .3: c += ["--jq", r.choice([".[0].status", "length", ".[]|[.databaseId,.workflowName]|@tsv", "map(.conclusion)"])]
    return c


REL_LIST = ["name", "tagName", "isDraft", "isLatest", "isPrerelease", "isImmutable", "createdAt", "publishedAt"]
RELEASE = ["apiUrl", "author", "assets", "body", "createdAt", "databaseId", "id", "isDraft", "isPrerelease", "isImmutable", "name", "publishedAt", "tagName", "tarballUrl", "targetCommitish", "uploadUrl", "url", "zipballUrl"]


def release(r, x):
    if r.random() < .5:
        c = ["release", r.choice(["list", "list", "ls"])] + flag_repo(r, x) + r.choice([[], [], ["--json", pick(r, REL_LIST)], ["--json", "tagName,isDraft", "--jq", r.choice([".[0].tagName", "length", ".[]|select(.isDraft)|.tagName"])]])
        for f in (["--limit", str(r.choice([1, 5, 30, 100, 150]))], ["-L", "0"], ["--exclude-drafts"], ["--exclude-pre-releases"], ["-O", r.choice(["asc", "desc", "up"])]):
            if r.random() < (.05 if f[1:] == ["0"] else .3): c += f
        return c
    tag = r.choice([[]] + [["v%d.0" % r.randrange(42)]] * 3 + [["pkg/a@%d.0" % r.randrange(40)], [r.choice(["nope", "..", "a b", "é", "v1.0?x"])]])
    return ["release", "view"] + tag + flag_repo(r, x) + r.choice([[], [], ["--json", pick(r, RELEASE)], ["--json", pick(r, RELEASE)], ["--json", "assets,body", "-q", r.choice([".assets[].name", ".body", ".assets|length"])], ["-q", "."], ["--web"][:0]])


REPO = "id name nameWithOwner owner parent templateRepository description homepageUrl url sshUrl mirrorUrl openGraphImageUrl visibility createdAt pushedAt updatedAt archivedAt isBlankIssuesEnabled hasIssuesEnabled hasWikiEnabled forkCount stargazerCount diskUsage defaultBranchRef isArchived isEmpty isFork isPrivate licenseInfo primaryLanguage watchers issues pullRequests viewerPermission viewerCanAdminister usesCustomOpenGraphImage".split()


def plain(r, n, x):
    """What bh prints as text only where no other gh is."""
    k = r.randrange(11)
    if k > 8: return ["pr", "status"] + flag_repo(r, x) + r.choice([[], [], ["-c"], ["--conflict-status"], ["--json", pick(r, [f for f in PULL if f not in ("comments", "reviews", "statusCheckRollup", "closingIssuesReferences")])], ["--json", "number,title", "-q", ".createdBy|length"]])
    if k < 6:
        g = "pr" if k < 3 else "issue"; at = r.choice([[str(n)] + flag_repo(r, x), ["#%d" % n] + flag_repo(r, x), ["https://github.com/%s/%s/%d" % (x, "pull" if g == "pr" else "issues", n)]]); return [g, "view"] + at + r.choice([[], [], ["--comments"], ["-c"]])
    if k == 6: return ["repo", "view"] + r.choice([[x], [x], ["https://github.com/" + x], ["github.com/" + x], ["r-1"], ["o/none"], [x, "-b", r.choice(["main", "a/b c"])]]) + r.choice([[], [], [], ["--json", pick(r, REPO)], ["--json", "nameWithOwner,defaultBranchRef", "-q", r.choice([".nameWithOwner", ".defaultBranchRef.name"])]])
    n = r.randrange(300); return ["run", "view"] + r.choice([[str(10**10 + n)], [str(10**10 + n)], ["--job", str(5 * 10**10 + n * 1000 + r.randrange(3))]]) + flag_repo(r, x) + r.choice([[], [], ["-v"], ["--exit-status"], ["--verbose", "--exit-status"]])


def search(r):
    prs = r.random() < .5; c = ["search", "prs" if prs else "issues"] + r.sample(["fix", "a b", "label:bug", "label:help wanted", 'say "x"', "é", "日本 語", "Привет мир", "→ 😀 x", "OR", "back\\slash y", "is:open"], r.randrange(4))
    if r.random() < .85: c += ["--json", pick(r, FOUND + ["isDraft"] * prs)]
    if "--json" in c and r.random() < .3: c += ["--jq", r.choice([".[].number", "length", ".[]|\"\\(.repository.nameWithOwner)#\\(.number) \\(.title)\"", "map(.state)|unique"])]
    for f, vs in (("--repo", ["o1/r-1", "o1/r-1,o2/r-2", "b/c"]), ("--limit", ["1", "5", "30", "100", "120", "300", "1000", "1001", "0"]), ("--state", ["open", "closed", "OPEN"]), ("--label", ["bug", "z,a b", "é"]), ("--owner", ["cli", "x,y"]), ("--author", ["@me", "ada", ""]), ("--assignee", ["ada"]), ("--created", [">2026-01-01"]), ("--updated", ["<2026-01-01"]), ("--sort", ["updated", "reactions-+1", "odd"]), ("--order", ["asc", "desc"]), ("--mentions", ["ada"]), ("--involves", ["ada"]), ("--commenter", ["ada"]), ("--closed", ["2026-01-01"])):
        if r.random() < .16: c += [f, r.choice(vs)]
    for f, vs in (("--base", ["main"]), ("--head", ["a b"]), ("--review", ["none", "approved"]), ("--review-requested", ["ada", "o/team"]), ("--reviewed-by", ["ada"]), ("--checks", ["success"]), ("--merged-at", [">2026-01-01"])):
        if r.random() < (.12 if prs else .01): c += [f, r.choice(vs)]
    if r.random() < .3: c += ["--merged" if prs else "--include-prs"]
    if r.random() < .2: c += ["-R", "o2/r-1"]
    if r.random() < .3: c += ["--"] + r.sample(["fix", "-label:bug", "a b", "--", "-x", "NOT y"], r.randrange(4))
    return c


def one(r, group):
    x, n = repo(r), r.randrange(1, 400)
    if r.random() < .08: n = 900000 + n
    g = group or r.choice(["pr", "pr", "issue", "list", "checks", "diff", "api", "api", "graph", "graph", "run", "run", "search", "release"])
    if g == "run": return run(r, x)
    if g == "release": return release(r, x)
    if g == "plain": return plain(r, n, x)
    if g == "search": return search(r)
    if g in ("pr", "issue"):
        fields = PULL if g == "pr" else ISSUE
        at = [str(n)] + flag_repo(r, x) if r.random() < .8 else ["https://github.com/%s/%s/%d" % (x, "pull" if g == "pr" or r.random() < .5 else "issues", n)] if r.random() < .8 else ["#%d" % n] + flag_repo(r, x)
        c = [g, "view"] + at
        if g == "issue" and r.random() < .3: return c + r.choice([["--comments"], ["-c"], ["--comments"], ["--comments", "--json", "number"]])
        if r.random() < .04: return [g, "view"] + at[1:] + ["--json", pick(r, fields)] + ["--"] + at[:1] + r.choice([[], [], ["--json"]])
        if r.random() < .35:
            j = r.choice(JQ_PULL if g == "pr" else JQ_PULL[:7:1])
            need = [f for f in fields if f in j] or ["number", "state", "author"]
            return c + ["--json", ",".join(dict.fromkeys(need + ["number", "state", "author", "comments"])), r.choice(["-q", "--jq"]), j]
        return c + ["--json", pick(r, fields)]
    if g == "list":
        c = ["pr", "list"] + flag_repo(r, x) + ["--json", pick(r, PULL)]
        if r.random() < .3: c = ["pr", "list"] + flag_repo(r, x) + ["--json", "number,title,state,author,isDraft", "--jq", r.choice(JQ_LIST)]
        if r.random() < .3: c = ["pr", "list"] + flag_repo(r, x)
        if r.random() < .35:
            c = ["issue", r.choice(["list", "list", "ls"])] + flag_repo(r, x) + r.choice([[], ["--json", pick(r, ISSUE)], ["--json", pick(r, ISSUE)], ["--json", "number,title,state,author", "--jq", r.choice([q for q in JQ_LIST if "isDraft" not in q])]])
            if r.random() < .6: c += [r.choice(["-L", "--limit"]), str(r.choice([1, 5, 30, 100, 101, 150, 250]))]
            for f, vs in (("--state", ["open", "closed", "all", "ALL", "merged"]), ("--search", ["fix in:title", "is:closed foo", "is:pr x", "TYPE:PR", "author:x OR author:y", "closed:>2026-01-01", 'says "x"']), ("--author", ["@me", "ada", "app/bot"]), ("--label", ["bug", "help wanted", "a,b", ""]), ("--assignee", ["ada", "@me"]), ("--mention", ["ada"]), ("--milestone", ["v1"])):
                if r.random() < .16: c += [f, r.choice(vs)]
            return c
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
    if k < 5: return headed(r, ["api", r.choice(["", "/"]) + "repos/%s/%s" % (x, r.choice(["pulls/%d" % n, "pulls/%d/files?per_page=5" % n, "pulls/%dx" % n, "commits/abc%d?x=1&y=a%%20b" % n, "contents/a/b.ts?ref=main", "issues/%d/comments" % n, ""]).rstrip("/"))] + jq(JQ_API))
    if r.random() < .3: return asked(r, n) + jq([".items|length", ".", ".total", "keys"])
    if k == 5: return ["api", "fake/any/%d" % n] + jq([".", ".id", ".[0]", "..|strings", "length", "type", "tostring"])
    if k == 6: return ["api", "fake/" + r.choice(["204", "text", "esc", "bin", "empty", "broken", "badutf", "moved?%d" % n, "dots/%d" % n, "dots/%d" % n, "twice", "nul", "scope", "html"])] + jq([".", ".a"])
    if k == 7: return ["api", "fake/status/%d?%d" % (r.choice([400, 403, 404, 409, 410, 422, 500, 503]), n)] + jq([".", ".message"]) + (["--silent"] if r.random() < .1 else [])
    if r.random() < .15: return ["api", "fake/large/%d%s" % (n, "?bad=1" if r.random() < .2 else "")] + r.choice([[], [], [], ["--silent"], ["--jq", ".a|length"], ["--jq", ".a[-1]"]])
    c = ["api", "--paginate", "fake/pages/%d%s" % (r.choice([0, 1, 5, 100, 101, 250]), r.choice(["", "?per_page=50", "?wrap=1", "?per_page=7"]))]
    return c + r.choice([[], ["--slurp"], ["--jq", ".[].n"], ["--jq", "length"], ["--jq", ".[]|\"\\(.n) \\(.t)\""], ["-H", "Accept: application/vnd.github+json"], ["--silent"]])


CONFIG = "version: 1\ngit_protocol: https\naliases:\n    co: pr checkout\nhttp_unix_socket: %s\n"
HOSTS = "github.com:\n    git_protocol: https\n    oauth_token: gho_madeup\n    user: ada\n    users:\n        ada:\n            oauth_token: gho_madeup\n"


def unseen(c, code):
    """Whether fake_github.py refuses what gh asks for here without printing it: with --comments the projects, else the comments after the first hundred."""
    n = int(re.search(r"(\d+)$", next(w for w in c[2:] if re.search(r"^#?\d+$|/\d+$", w)))[1]); projects = n % 7 != 3 and (n % 23 == 5 or n % 29 == 6)
    # Refused both, each names the one it met first.
    if {"-c", "--comments"} & set(c): return projects and (code == 0 or n % 6 == 1)
    return c[0] == "pr" and n % 6 == 1 and "--json" not in c and code == int(projects)


def main():
    ours, original = map(os.path.abspath, sys.argv[1:3])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    count = int(sys.argv[4]) if len(sys.argv) > 4 else 1500
    group = sys.argv[5] if len(sys.argv) > 5 else None
    r = random.Random(seed)
    cases = [one(r, group) for _ in range(count)]
    d = tempfile.mkdtemp(prefix="gh-compare-")
    conf, handed = d + "/conf", d + "/handed"
    # With TLS=1 a server set up by with_tls.sh answers as api.github.com.
    tls = os.environ.get("TLS") == "1"
    os.makedirs(conf); os.makedirs(handed)
    # Each program and call has a socket of its own, so that what it costs can be counted.
    for i in range(count * 2 + 1): os.makedirs("%s/%d" % (conf, i)); open("%s/%d/config.yml" % (conf, i), "w").write(CONFIG % ("%s/s%d" % (d, i)) if not tls else "version: 1\n"); open("%s/%d/hosts.yml" % (conf, i), "w").write(HOSTS)
    # Marks each call that was handed over, then runs the original.
    __import__("shutil").copy(os.environ["MARK"], d + "/original")
    log = open(d + "/fake.log", "w")
    os.environ["EVENTS"] = os.environ.get("EVENTS") or ["200", "200", "404", "403", "500"][seed % 5]
    fake = subprocess.Popen(["sleep", "300"] if tls else [sys.executable, HERE + "/fake_github.py", "--many", d, str(count * 2 + 1)], stderr=log)
    while not tls and not os.path.exists(d + "/ready"): time.sleep(.02)
    env = {"HOME": d, "PATH": "/usr/bin:/bin", "XDG_CACHE_HOME": d + "/cache1", "XDG_STATE_HOME": d + "/state", "DO_NOT_TRACK": "true", "GH_NO_UPDATE_NOTIFIER": "1", "BLOOD_GH_ORIGINAL": d + "/original", "TARGET": original}

    # With NO_GH=1, under alone.sh, there is no other gh for ours to hand over to, as it lies in gh's own place.
    sole = os.environ.get("NO_GH") == "1"; mine = ours; cant = (b"bh: unsupported command, options or configuration", b"error connecting to api.github.com")
    if sole:
        assert os.environ.get("ALONE"); del env["BLOOD_GH_ORIGINAL"], env["TARGET"]
        if os.path.exists("/usr/bin/gh"): mine = "/usr/bin/gh"; subprocess.run(["mount", "--bind", ours, mine], check=True)
        # Scripts tell a missing login by gh's exit status.
        for c in (["pr", "list", "-R", "o/r"], ["api", "user"], ["run", "list", "-R", "o/r"]):
            codes = [subprocess.run([x] + c, env={"HOME": d + "/nobody", "PATH": "/usr/bin:/bin"}, capture_output=True, stdin=subprocess.DEVNULL, timeout=40).returncode for x in (mine, original)]
            assert codes == [4, 4], (c, codes)

    def ask(i):
        out = []
        mark = "%s/%d" % (handed, i)
        for k, prog in enumerate((mine, original)):
            who = {} if i % 3 else {"AI_AGENT": "some-agent"}
            try: p = subprocess.run([prog] + cases[i], env=dict(env, HANDED=mark, GH_CONFIG_DIR="%s/%d" % (conf, i * 2 + k), XDG_CACHE_HOME="%s/cache%d" % (d, k), **who), capture_output=True, stdin=subprocess.DEVNULL, timeout=40)
            except subprocess.TimeoutExpired: out.append(("hung", b"", b"")); continue
            out.append((p.returncode, p.stdout, p.stderr))
        if sole and out[0][0] == 1 and not out[0][1] and out[0][2].startswith(cant): return [out[1], out[1]], True
        return out, os.path.exists(mark)

    # gh looks up once a day what GitHub can do. That isn't the first call's cost, so it's done before.
    for k in (0, 1):
        for c in (["pr", "list", "-R", "o/r", "--json", "number", "--search", "x"], ["pr", "checks", "7", "-R", "o/r"], ["pr", "view", "7", "-R", "o/r", "--json", "isInMergeQueue"]): subprocess.run([original] + c, env=dict(env, XDG_CACHE_HOME="%s/cache%d" % (d, k), GH_CONFIG_DIR="%s/%d" % (conf, count * 2)), capture_output=True, stdin=subprocess.DEVNULL)
    try:
        with ThreadPoolExecutor(int(os.environ.get("JOBS", "14"))) as ex: got = list(ex.map(ask, range(count)))
    finally: fake.kill()
    own, over, bad, spared = Counter(), Counter(), 0, []
    for c, ((a, b), h) in zip(cases, got):
        k = " ".join(c[:2]) if c[0] != "api" else "api graphql" if c[1:2] == ["graphql"] else "api rest"
        (over if h else own)[k] += 1
        if h and os.environ.get("SHOW_HANDED"): print("handed over", c, b[0], b[2][:100])
        if a == b: continue
        # Both ask for more than they print in places, gh more often, and it fails when it is refused that.
        if c[1:2] == ["view"] and c[0] in ("pr", "issue") and b[0] == 1 and unseen(c, a[0]) and b[2].startswith((b"non-200 OK status code", b"GraphQL: Something went wrong")): spared.append(c); continue
        bad += 1
        if bad > 12: continue
        print("DIFF", json.dumps(c, ensure_ascii=False))
        for what, p, q in zip(("exit", "out", "err"), a, b):
            if p == q: continue
            if what == "exit": print("  exit ours", p, "gh", q); continue
            at = next((i for i in range(min(len(p), len(q))) if p[i] != q[i]), min(len(p), len(q)))
            print("  %s at %d of %d/%d\n    ours %r\n    gh   %r" % (what, at, len(p), len(q), p[max(0, at - 60):at + 90], q[max(0, at - 60):at + 90]))
    log.close()
    used = {}
    for l in [] if tls else open(d + "/tally"):
        i, a, b, path = l.split(" ", 3)
        # Both ask this once a day, and calls that run side by side may ask it at once.
        if path.strip() == "/event-subscriptions": continue
        u = used.setdefault(int(i), [0, 0]); u[0] += int(a); u[1] += int(b)
    more = []; total = {}
    for i, c in enumerate(cases):
        a, b = used.get(i * 2, [0, 0]), used.get(i * 2 + 1, [0, 0]); t = total.setdefault(" ".join(c[:2]) if c[0] != "api" else "api graphql" if c[1] == "graphql" else "api rest", [0, 0, 0, 0])
        for j, n in enumerate(a + b): t[j] += n
        if a[0] > b[0] or a[1] > b[1]: more.append((a, b, got[i][1], c))
    for k, t in sorted(total.items()): print("cost %-13s %5d %5d %5d %5d" % ((k.replace(" ", "_"),) + tuple(t)))
    # Where gh was refused something it had asked less by then.
    more = [m for m in more if not any(m[3] is c for c in spared)]
    # The one exception: for a pull request that doesn't exist, `pr diff` has asked for the diff before gh words it.
    more = [m for m in more if not (m[3][:2] == ["pr", "diff"] and m[0] == [1, m[1][1]] and m[1][0] == 0 and (m[2] or sole))]
    # A reply that can't be trusted counts as a broken connection: the original asks again.
    more = [m for m in more if not (m[2] and m[0] == [2, 0] and any(w in ("fake/nul", "fake/twice") for w in m[3]))]
    # For a tag gh asks twice at once and drops one question when the other is answered soon enough. Here they
    # come one after the other: never more than both, and for a draft the one that fetches it.
    more = [m for m in more if not (m[3][:2] == ["release", "view"] and m[0][0] <= 2 and m[0][1] <= 1)]
    for a, b, h, c in more: print("MORE %s than %s%s %s" % (a, b, ", handed over" if h else "", json.dumps(c, ensure_ascii=False)[:300]))
    for l in list(dict.fromkeys(open(d + "/fake.log").read().split("\n")))[:6]:
        if l: print("fake github said:", l[:400])
    for k in sorted(own | over): print("%-13s %5d here, %4d handed over" % (k, own[k], over[k]))
    # What bh asks about and then leaves to gh costs twice. Some of these calls are odd on purpose, most aren't.
    for k in sorted(own | over):
        if k[:3] != "api" and own[k] + over[k] >= 20 and over[k] > .4 * (own[k] + over[k]): print("TOO MANY handed over:", k); bad += 1
    print("%d of %d equal, %d different%s (seed %d)" % (count - bad - len(spared), count, bad, ", %d where gh is refused what it doesn't print" % len(spared) if spared else "", seed))
    if "TOKEN SENT" in open(d + "/fake.log").read(): print("Traceback: the token went to another host"); bad += 1
    sys.exit(bad + len(more) > 0)


main()

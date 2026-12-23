"""A made-up GitHub on a Unix socket, for asking two `gh` programs the same thing.

Answers depend only on the request, so both get the same. GraphQL queries are really executed, which
lets the programs ask differently. Every value is invented here.
"""
import collections, functools, gzip, hashlib, json, os, random, re, socketserver, sys
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlsplit

WORDS = ["fix", "add", "tests", "the <b>", "a & b", "naïve", "日本", "😀", "\"quoted\"", "back\\slash", "tab\there", "line\nbreak", "\r\n", "\u2028", "\x7f", "", " ", "\x1b[31mred", "\u0085", "it's", "v1.2.3", "$(x)", "`code`", "# head", "null"]


def rng(*key): return random.Random(hashlib.sha256(repr(key).encode()).hexdigest())


def text(r, n=4, plain=False):
    ws = WORDS[:2] + ["main", "cli", "docs", "ci"] if plain else WORDS
    return " ".join(r.choice(ws) for _ in range(r.randrange(1, n + 1)))


def when(r): return "20%02d-%02d-%02dT%02d:%02d:%02dZ" % (r.randrange(15, 27), r.randrange(1, 13), r.randrange(1, 29), r.randrange(24), r.randrange(60), r.randrange(60))
def maybe(r, v, p=0.3): return None if r.random() < p else v
def oid(r): return "%040x" % r.getrandbits(160)


def actor(r, null=0.1):
    if r.random() < null: return None
    login = r.choice(["ada", "grace-h", "linus", "x1", "Ümit"])
    if null and r.random() < 0.2: return {"__typename": "Bot", "id": "BOT_" + login, "login": login + "-bot"}
    return {"__typename": "User", "id": "U_" + login, "login": login, "name": maybe(r, r.choice(["Ada L", "Grace", "名前", "O'Neil", ""])), "databaseId": r.randrange(1, 10**9)}


def reactions(r): return [{"content": c, "users": {"totalCount": r.choice([0, 0, 1, 12])}} for c in ("THUMBS_UP", "THUMBS_DOWN", "HEART")]
def size(r): return r.choice([0, 0, 1, 2, 3, 5, 12, 13, 14, 30, 60, 100, 101, 205, 230])
def small(r): return r.choice([0, 1, 2, 3])


def comment(r):
    return {"id": "IC_%d" % r.randrange(10**6), "author": actor(r), "authorAssociation": r.choice(["MEMBER", "NONE"]), "body": text(r, 12), "createdAt": when(r), "includesCreatedEdit": r.random() < .5,
            "isMinimized": r.random() < .2, "minimizedReason": maybe(r, "spam"), "reactionGroups": maybe(r, reactions(r), .1), "url": "https://github.com/o/r/pull/1#c%d" % r.randrange(999), "viewerDidAuthor": r.random() < .3}


def review(r):
    return {"id": "PRR_%d" % r.randrange(10**6), "author": actor(r), "authorAssociation": "MEMBER", "body": text(r, 6), "submittedAt": maybe(r, when(r)), "includesCreatedEdit": r.random() < .5,
            "reactionGroups": reactions(r), "state": r.choice(["APPROVED", "COMMENTED", "PENDING"]), "url": "https://github.com/o/r/pull/1#r%d" % r.randrange(999), "commit": maybe(r, {"oid": oid(r)}, .1)}


def context(r):
    # Few names and times, so that repeats and ties happen.
    t = lambda: "2026-01-0%dT0%d:%02d:00Z" % (r.randrange(1, 4), r.randrange(3), r.choice([0, 7, 30]))
    req = r.random() < .4
    if r.random() < .3:
        return {"__typename": "StatusContext", "context": r.choice(["ci/a", "ci/b", "deploy", "lint"]), "state": r.choice(["SUCCESS", "FAILURE", "PENDING", "ERROR", "EXPECTED"]), "targetUrl": maybe(r, "https://x.test/%d" % r.randrange(50)), "createdAt": t(), "description": maybe(r, text(r, 3)), "isRequired": req}
    done = r.random() < .8
    run = {"event": r.choice(["push", "pull_request"]), "workflow": {"name": r.choice(["CI", "Release", "té"])}}
    return {"__typename": "CheckRun", "name": r.choice(["test (%d)" % r.randrange(40), "build", "lint", "e2e"]), "checkSuite": {"workflowRun": maybe(r, run, .2)}, "status": "COMPLETED" if done else r.choice(["QUEUED", "IN_PROGRESS"]),
            "conclusion": r.choice(["SUCCESS"] * 6 + ["FAILURE", "NEUTRAL", "SKIPPED", "CANCELLED", "TIMED_OUT", "STALE"]) if done else None, "startedAt": maybe(r, t(), .1), "completedAt": t() if done else None, "detailsUrl": "https://github.com/o/r/runs/%d" % r.randrange(200), "isRequired": req}


def linked(r): return {"id": "I_%d" % r.randrange(999), "number": r.randrange(1, 999), "url": "https://github.com/o/r/issues/1", "title": text(r), "state": r.choice(["OPEN", "CLOSED"]), "repository": {"id": "R_1", "name": "r", "nameWithOwner": "o/r", "owner": {"id": "O_1", "login": "o"}}}


@functools.lru_cache(4000, typed=True)  # 1 and true are different numbers here
def thing(owner, name, number, pull=None, size=size):
    r = rng("thing", owner, name, number)
    if pull is None: pull = r.random() < .5
    base = {"id": "PR_%s_%s_%d_%d" % (owner, name, number, pull), "number": number, "title": text(r, 5), "body": text(r, 30), "state": r.choice(["OPEN", "CLOSED"] + ["MERGED"] * pull), "closed": r.random() < .5, "url": "https://github.com/%s/%s/pull/%d" % (owner, name, number),
            "createdAt": when(r), "updatedAt": when(r), "closedAt": maybe(r, when(r)), "author": actor(r), "assignees": [dict(actor(r, 0), __typename="User") for _ in range(small(r))],
            "labels": [{"id": "L%d" % i, "name": text(r, 2, True), "description": maybe(r, text(r)), "color": "d73a4a"} for i in range(small(r))], "milestone": maybe(r, {"number": 3, "title": text(r), "description": maybe(r, text(r)), "dueOn": maybe(r, when(r))}, .6),
            "reactionGroups": reactions(r), "comments": [comment(r) for _ in range(size(r))]}
    if not pull:
        rel = lambda: [linked(r) for _ in range(small(r))]
        return dict(base, __typename="Issue", isPinned=r.random() < .2, stateReason=maybe(r, "COMPLETED"), closedByPullRequestsReferences=[linked(r) for _ in range(r.choice([0, 1, 130]))], issueType=maybe(r, {"id": "IT", "name": "Bug", "description": maybe(r, "d"), "color": "RED"}, .5),
                    parent=maybe(r, linked(r), .6), subIssues=rel(), subIssuesSummary={"total": 3, "completed": 1, "percentCompleted": r.choice([0, 33, 100])}, blockedBy=rel(), blocking=rel())
    person = lambda: r.choice([lambda: actor(r), lambda: {"__typename": "Team", "name": "Core " + text(r, 1), "slug": "core", "organization": {"login": "o"}}])()
    commits = [{"commit": {"authors": [{"name": text(r, 2, True), "email": "a@b.test", "user": maybe(r, dict(actor(r, 0)))} for _ in range(r.choice([1, 1, 2]))], "messageHeadline": text(r), "messageBody": text(r, 9), "oid": oid(r), "committedDate": when(r), "authoredDate": when(r)}} for _ in range(r.choice([1, 2, 40]))]
    contexts = [context(r) for _ in range(size(r))]
    head = {"commit": {"statusCheckRollup": {"contexts": contexts} if contexts else None}}
    return dict(base, __typename="PullRequest", fullDatabaseId=str(r.randrange(10**10)), additions=r.randrange(5000), deletions=r.randrange(99), changedFiles=r.randrange(60), baseRefName="main", baseRefOid=oid(r), headRefName=r.choice(["fix/a", "b", "dépendance"]), headRefOid=oid(r),
                headRepository=maybe(r, {"id": "R_1", "owner": {"id": "O_1", "login": owner}, "name": name, "nameWithOwner": owner + "/" + name}, .15), headRepositoryOwner=actor(r), isCrossRepository=r.random() < .5, isDraft=r.random() < .3, maintainerCanModify=r.random() < .5, mergeable=r.choice(["MERGEABLE", "UNKNOWN", "CONFLICTING"]),
                mergeStateStatus=r.choice(["CLEAN", "BLOCKED", "BEHIND", "UNKNOWN", "DIRTY"]), mergeCommit=maybe(r, {"oid": oid(r)}), potentialMergeCommit=maybe(r, {"oid": oid(r)}), mergedAt=maybe(r, when(r)), mergedBy=actor(r, .5), reviewDecision=maybe(r, r.choice(["APPROVED", "APPROVED", "CHANGES_REQUESTED", "REVIEW_REQUIRED"])),
                autoMergeRequest=maybe(r, {"authorEmail": maybe(r, "a@b.test"), "commitBody": maybe(r, text(r)), "commitHeadline": maybe(r, text(r)), "mergeMethod": "SQUASH", "enabledAt": when(r), "enabledBy": actor(r, 0)}, .7),
                reviews=[review(r) for _ in range(size(r))], latestReviews=[review(r) for _ in range(small(r))], files=[{"path": "src/%s.go" % text(r, 1), "additions": r.randrange(99), "deletions": 1, "changeType": r.choice(["ADDED", "MODIFIED"])} for _ in range(small(r))],
                commits=commits[:-1] + [dict(commits[-1], commit=dict(commits[-1]["commit"], **head["commit"]))], reviewRequests=[{"requestedReviewer": person()} for _ in range(small(r))], closingIssuesReferences=[linked(r) for _ in range(r.choice([0, 1, 2, 120]))])


# GraphQL: enough of the language to run what both programs send.
TOKEN = re.compile(r'\s*(?:,|(\.\.\.)|("(?:\\.|[^"\\])*")|(-?\d+(?:\.\d+)?)|(\$?[A-Za-z_]\w*)|([{}()\[\]:=!|@]))|\s+|#[^\n]*')


class Doc:
    def __init__(self, q):
        self.t = [m.group(m.lastindex) for m in TOKEN.finditer(q) if m.lastindex]
        self.i, self.frags, self.op, self.defaults = 0, {}, None, {}
        while self.i < len(self.t):
            w = self.next()
            if w == "fragment":
                n = self.next(); self.next(); self.next(); self.frags[n] = self.sel()
            elif w == "{": self.i -= 1; self.op = self.sel()
            else:
                assert w == "query", "only reads are allowed here, not " + w
                while self.peek() not in "({": self.next()
                if self.peek() == "(":
                    self.next()
                    while self.peek() != ")":
                        name = self.next()[1:]; self.next(); depth = 0
                        while not (self.peek() == ")" or self.peek().startswith("$") or self.peek() == "="): self.next()
                        if self.peek() == "=": self.next(); self.defaults[name] = self.value()
                    self.next()
                self.op = self.sel()

    def peek(self): return self.t[self.i]
    def next(self): self.i += 1; return self.t[self.i - 1]

    def value(self):
        w = self.next()
        if w == "[":
            out = []
            while self.peek() != "]": out.append(self.value())
            self.next(); return lambda v: [x(v) for x in out]
        if w == "{":
            out = {}
            while self.peek() != "}": k = self.next(); self.next(); out[k] = self.value()
            self.next(); return lambda v: {k: x(v) for k, x in out.items()}
        if w[0] == "$": return lambda v: v.get(w[1:], self.defaults[w[1:]](v) if w[1:] in self.defaults else None)
        if w[0] == '"': return lambda v: json.loads(w)
        if w in ("true", "false", "null"): return lambda v: json.loads(w)
        return lambda v: int(w) if re.fullmatch(r"-?\d+", w) else w

    def sel(self):
        assert self.next() == "{"
        out = []
        while self.peek() != "}":
            w = self.next()
            if w == "...":
                if self.peek() == "on": self.next(); t = self.next(); out.append(("on", t, self.sel()))
                else: out.append(("frag", self.next()))
                continue
            alias = name = w
            if self.peek() == ":": self.next(); name = self.next()
            args = {}
            if self.peek() == "(":
                self.next()
                while self.peek() != ")": k = self.next(); self.next(); args[k] = self.value()
                self.next()
            out.append(("field", alias, name, args, self.sel() if self.peek() == "{" else None))
        self.next()
        return out


def page(items, args):
    start = 0
    if args.get("after"): start = int(args["after"][2:].replace('"', "")) + 1
    if args.get("last"): part = items[-args["last"]:]; return {"nodes": part, "totalCount": len(items), "pageInfo": {"hasNextPage": False, "endCursor": None}}
    # How many there are may be asked without saying how many are wanted.
    if "first" not in args: return {"totalCount": len(items)}
    n = args.get("first") or 0
    assert 1 <= n <= 100, "first must be 1 to 100"
    end = min(start + n, len(items))
    # The cursor needs escaping wherever it is pasted.
    return {"nodes": items[start:end], "totalCount": len(items), "pageInfo": {"hasNextPage": end < len(items), "endCursor": 'c"%d' % (end - 1) if end > start else None}}


class Missing(Exception): pass


FACTS = ("id nameWithOwner description homepageUrl url sshUrl mirrorUrl openGraphImageUrl visibility viewerPermission viewerSubscription isBlankIssuesEnabled isSecurityPolicyEnabled hasProjectsEnabled hasWikiEnabled hasDiscussionsEnabled mergeCommitAllowed squashMergeAllowed rebaseMergeAllowed deleteBranchOnMerge isArchived isEmpty isFork isInOrganization "
         "isMirror isPrivate isTemplate isUserConfigurationRepository viewerCanAdminister viewerHasStarred usesCustomOpenGraphImage forkCount stargazerCount diskUsage parent templateRepository licenseInfo primaryLanguage watchers createdAt updatedAt pushedAt archivedAt").split()


@functools.lru_cache(100)
def facts(owner, name):
    r = rng("facts", owner, name); small = {"id": "R_2", "name": "up", "owner": {"id": "O_2", "login": "far"}}
    f = {k: r.random() < .5 for k in FACTS}; f.update({k: r.choice([None, "", text(r, 2)]) for k in ("homepageUrl", "mirrorUrl", "openGraphImageUrl", "viewerSubscription")}); f.update({k: r.randrange(9999) for k in ("forkCount", "stargazerCount", "diskUsage")}); f.update({k: when(r) for k in ("createdAt", "updatedAt")}); f.update({k: maybe(r, when(r)) for k in ("pushedAt", "archivedAt")})
    f.update(id="R_1", nameWithOwner=owner + "/" + name, description=r.choice([None, "", text(r, 7)]), url="https://github.com/%s/%s" % (owner, name), sshUrl="git@github.com:%s/%s.git" % (owner, name), visibility="PUBLIC", viewerPermission=r.choice(["ADMIN", "READ", None]), parent=maybe(r, small), templateRepository=maybe(r, small), licenseInfo=maybe(r, {"key": "mit", "name": "MIT License", "nickname": maybe(r, "x")}), primaryLanguage=maybe(r, {"name": "Go"}), watchers={"totalCount": r.randrange(99)}); return f


def release(repo, i):
    r = rng("release", repo, i); draft = r.random() < .3
    asset = lambda k: {"node_id": "RA_%d" % k, "name": r.choice(["tool-linux.tar.gz", "a b <c>.zip", "é.txt"]), "label": r.choice([None, "", "a label"]), "size": r.choice([0, 1023, 5 * 10**9]), "digest": r.choice([None, "sha256:%064x" % r.getrandbits(256)]), "state": "uploaded", "url": "https://api.github.com/x/%d" % k, "created_at": when(r), "updated_at": when(r), "download_count": r.randrange(10**6), "content_type": "application/gzip", "browser_download_url": "https://github.com/%s/d/%d" % (repo, k)}
    return {"id": 7 * 10**8 + i, "node_id": "RE_%d" % i, "tag_name": r.choice(["v%d.0", "v%d.0", "pkg/a@%d.0"]) % i, "name": r.choice([None, "", text(r, 3), "two  spaces \t and\ta tab "]), "body": r.choice([None, "", text(r, 9), "## What\r\n\r\n* " + text(r, 4) + "\n"]), "draft": draft, "prerelease": r.random() < .3, "immutable": r.random() < .3, "created_at": when(r), "published_at": None if draft else when(r), "target_commitish": "main",
            "url": "https://api.github.com/repos/%s/releases/%d" % (repo, i), "upload_url": "https://uploads.github.com/x{?name,label}", "tarball_url": maybe(r, "https://api.github.com/t"), "zipball_url": maybe(r, "https://api.github.com/z"), "html_url": "https://github.com/%s/releases/%d" % (repo, i), "assets": r.choice([[], [asset(k) for k in range(r.randrange(4))]]), "author": {"node_id": "U_1", "login": r.choice(["ada", "app[bot]"])}}


def job(repo, run, i):
    r = rng("job", repo, run, i); long = r.random() < .1
    step = lambda k: {"name": text(r, 3), "status": "completed", "conclusion": r.choice(["success", "failure", "failure", "timed_out", None]), "number": k, "started_at": maybe(r, when(r)), "completed_at": maybe(r, when(r))}
    steps = r.choice([None, [step(k) for k in range(1, r.randrange(1, 5))], [step(k) for k in range(1, r.randrange(2, 5))]]); steps and r.random() < .2 and steps.reverse()
    return {"id": 5 * 10**10 + (run - 10**10) * 1000 + i, "run_id": run, "status": r.choice(["completed"] * 12 + ["in_progress"]), "conclusion": r.choice(["success", "failure", "failure", "skipped", "cancelled", None]), "name": r.choice([text(r, 3), "build / test (a: b, %d)" % i, "Ünit 😀 " + "x" * r.randrange(75, 95) + "😀😀 end" if long else "job %d" % i]), "steps": steps, "started_at": when(r), "completed_at": maybe(r, when(r)), "html_url": "https://github.com/%s/job/%d" % (repo, i), "labels": ["ubuntu-latest"]}


def log_text(r):
    """A log as runners write them, with the things that a terminal would obey or a reader stumble over."""
    line = lambda: r.choice(["2026-01-02T03:04:05.0000000Z " + text(r, 5), "", "\x1b[36;1mcolour\x1b[0m", "tab\tand\x0bmore\x0c", "carriage\rreturn", "\u009b31m c1 \u0085", "日本 😀", "x" * r.choice([10, 200, 65533, 65534, 65535, 65536, 70000]) if r.random() < .1 else "y", "\r"])
    b = "".join(line() + r.choice(["\n", "\n", "\r\n"]) for _ in range(r.randrange(30))).encode() + r.choice([b"", b"no end", b"\r"])
    if r.random() < .06: at = r.randrange(len(b) + 1); b = b[:at] + b"\xff" + b[at:] + r.choice([b"", b"z" * 5000])
    return (b"\xef\xbb\xbf" if r.random() < .2 else b"") + b


@functools.lru_cache(200)
def run_zip(repo, run):
    import io, zipfile
    r = rng("zip", repo, run); out = io.BytesIO(); z = zipfile.ZipFile(out, "w", r.choice([zipfile.ZIP_DEFLATED, zipfile.ZIP_DEFLATED, zipfile.ZIP_STORED])); total = rng("jobs", repo, str(run)).choice([0, 1, 3, 120])
    for i in range(total):
        j = job(repo, run, i); units = j["name"].replace("/", "").replace(":", "").encode("utf-16-le", "surrogatepass")[:180]; name = units.decode("utf-16-le", "replace").strip(); how = r.random()
        if how < .75: z.writestr("%d_%s.txt" % (i, name), log_text(r))
        elif how < .85: z.writestr("-%d_%s.txt" % (r.randrange(10**9), name), log_text(r))
        for s in j["steps"] or []:
            if r.random() < (.9 if how < .6 else 0): z.writestr("%s/%d_%s.txt" % (name, s["number"], s["name"].replace("/", "")[:40]), log_text(r))
    if r.random() < .3: z.writestr("odd.txt", b"x"); z.comment = b"a remark"
    z.close(); return out.getvalue()


def field(o, name, args, v):
    if name == "__typename": return o.get("__typename", "Thing")
    k = o.get("__kind")
    if k == "root":
        if name == "viewer": return {"login": "ada"}
        if name == "repository": return {"__kind": "repo", "owner": args["owner"], "name": args["name"]}
        if name == "node":
            m = re.fullmatch(r"PR_(.*)_(.*)_(\d+)_(\d)", args["id"]); return thing(m[1], m[2], int(m[3]), bool(int(m[4])))
        if name == "search" and args["type"] == "ISSUE":
            # What `pr status` asks: one's own, and those that wait for one's review.
            r = rng("mine", args["query"]); n = r.choice([0, 0, 1, 3, 10, 14]); w = args["query"].split(" ")[0][5:].split("/")
            return {"issueCount": n, "edges": [{"node": thing(w[0], w[1], r.randrange(1, 200), True, small)} for _ in range(min(n, args["first"]))]}
        if name == "search":
            assert args["type"] == "ISSUE_ADVANCED"
            q = args["query"]; r = rng("search", q)
            items = [dict(thing("o", "r", r.randrange(1, 150), "type:issue" not in q, small), body="asked: " + q) for _ in range(size(r))]
            if args.get("last"): args = {"first": args["last"], "after": args.get("after")}
            out = page(items, args); out["issueCount"] = len(items); return out
        if name == "__type":
            fs = {"PullRequest": ["isInMergeQueue", "isMergeQueueEnabled"], "StatusCheckRollupContextConnection": ["checkRunCount", "checkRunCountsByState", "statusContextCount", "statusContextCountsByState"], "WorkflowRun": ["event"], "Release": ["name", "immutable"]}.get(args["name"], [])
            return {"fields": [{"name": f} for f in fs], "enumValues": [{"name": f} for f in ("ISSUE", "ISSUE_ADVANCED", "REPOSITORY")]}
    if k == "repo":
        if name == "releases":
            r = rng("releases", o["owner"], o["name"]); xs = [release(o["owner"] + "/" + o["name"], i) for i in range(size(r))]
            if args["orderBy"]["direction"] == "ASC": xs.reverse()
            return page([{"name": x["name"], "tagName": x["tag_name"], "isDraft": x["draft"], "immutable": x["immutable"], "isLatest": i == 1, "isPrerelease": x["prerelease"], "createdAt": x["created_at"], "publishedAt": x["published_at"]} for i, x in enumerate(xs)], args)
        if name == "release":
            m = re.fullmatch(r"(?:v|pkg/a@)(\d+)\.0", args["tagName"]); x = release(o["owner"] + "/" + o["name"], int(m[1])) if m and int(m[1]) < 40 else None
            return x and {"databaseId": x["id"], "isDraft": x["draft"]}
        if name == "owner": return {"id": "O_1", "login": o["owner"]}
        if name in FACTS: return facts(o["owner"], o["name"])[name]
        if name == "hasIssuesEnabled": return o["name"] != "r-2"
        if name == "defaultBranchRef": return {"name": "main"}
        if name in ("pullRequest", "issueOrPullRequest"):
            if args["number"] >= 900000: raise Missing("Issue" if name != "pullRequest" else "PullRequest", args["number"], o)
            return thing(o["owner"], o["name"], args["number"], True if name == "pullRequest" else None)
        if name == "issue":
            t = thing(o["owner"], o["name"], args["number"], None)
            if t["__typename"] != "Issue": raise Missing("Issue", args["number"], o)
            return t
        if name == "issues":
            st = args.get("states") or []; st = [st] if isinstance(st, str) else st; by = {k: x for k, x in (args.get("filterBy") or {}).items() if x}
            r = rng("issues", o["owner"], o["name"], sorted(st), sorted(by.items()))
            return page([dict(thing(o["owner"], o["name"], r.randrange(1, 200), False, small), body="states %s %s" % (sorted(st), sorted(by.items()))) for _ in range(size(r))], args)
        if name == "pullRequests":
            st = args.get("states") or []; st = [st] if isinstance(st, str) else st
            r = rng("list", o["owner"], o["name"], sorted(st), args.get("baseRefName"), args.get("headRefName"))
            edges = lambda p: dict(p, edges=[{"node": x} for x in p.get("nodes", [])])
            return edges(page([dict(thing(o["owner"], o["name"], r.randrange(1, 200), True, small), body="states %s %s %s" % (sorted(st), args.get("baseRefName"), args.get("headRefName"))) for _ in range(size(r))], args))
    if name == "contexts" and "first" not in args:
        count = lambda t, state: (lambda c: [{"state": k, "count": n} for k, n in sorted(c.items())])(collections.Counter(state(x) for x in o["contexts"] if x["__typename"] == t))
        a, b = count("CheckRun", lambda x: x["conclusion"] if x["status"] == "COMPLETED" else x["status"]), count("StatusContext", lambda x: x["state"]); return {"checkRunCount": sum(x["count"] for x in a), "checkRunCountsByState": a, "statusContextCount": sum(x["count"] for x in b), "statusContextCountsByState": b}
    if name == "baseRef":
        r = rng("rule", o["id"]); return maybe(r, {"branchProtectionRule": maybe(r, {"requiresStrictStatusChecks": r.random() < .6, "requiredApprovingReviewCount": r.choice([0, 1, 2])})})
    if name == "projectItems":
        r = rng("projects", o["id"]); return page([{"id": "PVTI_%d" % i, "project": {"id": "PVT_1", "title": text(r, 3)}, "status": maybe(r, {"__typename": "ProjectV2ItemFieldSingleSelectValue", "optionId": "a1", "name": r.choice(["Todo", "In <b> \u00e9", ""])}, .4)} for i in range(r.choice([0, 0, 1, 2, 3, 130]))], args)
    if name == "fieldValueByName" and "status" in o: return o["status"]
    if name not in o: raise KeyError("no field %s on %s" % (name, o.get("__typename", k)))
    x = o[name]
    if isinstance(x, list) and name not in ("reactionGroups", "fields", "nodes", "enumValues", "edges", "checkRunCountsByState", "statusContextCountsByState"): return page(x, args)
    return x


def run(doc, o, sel, v):
    if o is None: return None
    if isinstance(o, list): return [run(doc, x, sel, v) for x in o]
    out = {}
    for s in sel:
        if s[0] == "on":
            if o.get("__typename") == s[1]: out.update(run(doc, o, s[2], v))
        elif s[0] == "frag": out.update(run(doc, o, doc.frags[s[1]], v))
        else:
            try: x = field(o, s[2], {k: f(v) for k, f in s[3].items()}, v)
            except Missing as e: e.path = s[1]; raise
            out[s[1]] = run(doc, x, s[4], v) if s[4] else x
    return out


def points(doc, sel, v, times=1):
    """How many requests GitHub counts for a selection: one per list, for each item the lists around it may hold."""
    n = 0
    for s in sel:
        if s[0] == "on": n += points(doc, s[2], v, times)
        elif s[0] == "frag": n += points(doc, doc.frags[s[1]], v, times)
        else:
            a = {k: f(v) for k, f in s[3].items()}; many = a.get("first") or a.get("last")
            n += (times if many else 0) + (points(doc, s[4], v, times * (many or 1)) if s[4] else 0)
    return n


def anything(r, d=0):
    k = r.randrange(8 if d < 4 else 5)
    if k == 0: return r.choice([None, True, False])
    if k == 1: return r.choice([0, 1, -3, 12345678901, 1.5, 1e-7, 1e21, 0.1])
    if k < 5: return text(r)
    if k == 5: return [anything(r, d + 1) for _ in range(small(r))]
    return {r.choice(["id", "name", "state", "a b", "ключ", "url"]) + str(i or ""): anything(r, d + 1) for i in range(small(r))}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass

    def count(self, rest, graphql):
        """Notes what a request costs of GitHub's hourly limits, for `--many`."""
        if getattr(self.server, "tally", None): os.write(self.server.tally, b"%s %d %d %s\n" % (self.server.name.encode(), rest, graphql, self.path.split("?")[0].encode()))

    def send(self, status, body, kind="application/json; charset=utf-8", headers=()):
        r = rng("wire", self.path, body[:200], len(body))
        self.send_response(status)
        if kind: self.send_header("Content-Type", kind)
        for k, x in headers: self.send_header(k, x)
        # Go asks for gzip by itself too.
        if "gzip" in self.headers.get("Accept-Encoding", "") and r.random() < .5 and body and not any(h[0] == "Content-Encoding" for h in headers): body = gzip.compress(body, 1); self.send_header("Content-Encoding", "gzip")
        if status == 204: self.end_headers(); return
        if r.random() < .5:
            self.send_header("Transfer-Encoding", "chunked"); self.end_headers()
            i = 0
            while i < len(body): n = r.choice([1, 7, 4096, 70000]); c = body[i:i + n]; self.wfile.write(b"%x\r\n%s\r\n" % (len(c), c)); i += n
            self.wfile.write(b"0\r\n\r\n")
        else: self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    asked = b""

    def dump(self, x, r):
        t = json.dumps(x, ensure_ascii=r.random() < .5, separators=r.choice([(",", ":"), (", ", ": ")])).encode("utf-8", "surrogatepass")
        # A repository named odd-FIELD-HOW gets that field with a value of another type, twice or in capitals.
        m = re.search(rb"odd-(\w+)-(text|number|yes|list|object|twice|upper)", self.path.encode() + b" " + self.asked)
        if not m: return t
        key = b'"' + m[1] + b'":'; value = {b"text": b'"true"', b"number": b"1", b"yes": b"true", b"list": b"[true]", b"object": b'{"a":1}'}.get(m[2]); assert key in t, "nothing to bend"
        if m[2] == b"twice": return t.replace(key, key + b'"first",' + key)
        if m[2] == b"upper": return t.replace(key, key.upper())
        # The bent one comes last, so it counts for whoever takes the last.
        return re.sub(re.escape(key) + rb'\s*(?:"(?:[^"\\]|\\.)*"|[-\w.]+|(?=[\[{]))', lambda h: key + value + (b',"was":' if h[0].rstrip().endswith(b":") else b""), t)

    def do_POST(self):
        raw = self.asked = self.rfile.read(int(self.headers["Content-Length"]))
        q = json.loads(raw); r = rng(json.dumps(q, sort_keys=True))
        try: d = Doc(q["query"]); self.count(0, max(1, round(points(d, d.op, q.get("variables") or {}) / 100)))
        except Exception: self.count(0, 1)
        # Refusals where gh has two ways to word them: lists of releases, and what comes after the first hundred comments.
        if "none" in ((q.get("variables") or {}).get("name"), (q.get("variables") or {}).get("repo")): return self.send(200, json.dumps({"data": {"repository": None}, "errors": [{"type": "NOT_FOUND", "path": ["repository"], "message": "Could not resolve to a Repository with the name 'o/none'."}]}).encode())
        if "projectItems" in q["query"] and "number" in (q.get("variables") or {}):
            n = q["variables"]["number"]
            if n % 7 == 3: return self.send(200, b'{"errors":[{"type":"INSUFFICIENT_SCOPES","locations":[{"line":1,"column":2}],"message":"Your token has not been granted the required scopes to execute this query. The \'title\' field requires one of the following scopes: [\'read:project\'], but your token has only been granted the: [\'repo\'] scopes."}]}')
            if n % 23 == 5: return self.send(200, b'{"errors":[{"message":"Something went wrong <b>"}]}')
            if n % 29 == 6: return self.send(502, b"<html>bad gateway</html>", "text/html")
        v = q.get("variables") or {}; m = re.fullmatch(r"\w+?_(.*)_(\d+)_\d", str(v.get("id", ""))); no = None
        if "releases(" in q["query"]: no = rng("no releases", v.get("owner"), v.get("name"), v.get("perPage"))
        elif m and int(m[2]) % 6 == 1 and re.search(r"\b(comments|reviews|closingIssuesReferences|closedByPullRequestsReferences)\b", q["query"]): no = rng("no page", v["id"])
        if no and no.random() < (.2 if "releases(" in q["query"] else 1):
            code = no.choice([401, 403, 404, 500, 502]); return self.send(code, *no.choice([(b'{"message":"No <b>\\u00e9 \\"way\\"","errors":[{"message":"x"}]}', "application/json; charset=utf-8"), (b"<html>\n\ttab \xc3\xa9</html>", "text/html"), (b"", "text/plain")]))
        assert self.path == "/graphql" and self.headers["Authorization"] == "token gho_madeup", "wrong token or path"
        try: out = {"data": run(d := Doc(q["query"]), {"__kind": "root"}, d.op, q.get("variables") or {})}
        except Missing as e:
            kind, n, repo = e.args
            # Other ways to fail, by the last digit.
            if n % 10 == 1: return self.send(502, b"<html>bad gateway</html>", "text/html")
            if n % 20 == 16: return self.send(200, b"<html>sign in to the network</html>", "text/html", headers=[("X-GitHub-SSO", "required; url=https://github.com/orgs/o/sso?x=1")])
            if n % 10 == 2: return self.send(401, b'{"message":"Bad credentials","documentation_url":"https://docs"}')
            if n % 10 == 3: return self.send(403, b'{"message":"You have exceeded a secondary rate limit.\\nWait a <b>","errors":["one",{"resource":"R","field":"f","code":"invalid"}]}', headers=[("X-GitHub-SSO", "required; url=https://github.com/orgs/o/sso?x=1")] if n % 20 == 3 else [("X-OAuth-Scopes", "gist, admin:org"), ("X-Accepted-OAuth-Scopes", "read:org, repo")])
            if n % 10 == 4: out = {"errors": [{"type": "RATE_LIMITED", "message": "API rate limit exceeded for user ID 1."}]}
            elif n % 10 == 5: out = {"data": {"repository": None}, "errors": [{"type": "FORBIDDEN", "path": ["repository", 0, "x"], "extensions": {"saml_failure": True}, "message": "Resource protected by organization SAML enforcement."}, {"message": "two <b>"}]}
            else: out = {"data": {"repository": {"hasIssuesEnabled": repo["name"] != "r-2", e.path: None}}, "errors": [{"type": "NOT_FOUND", "path": ["repository", e.path], "message": "Could not resolve to a %s with the number of %d." % (kind if e.path != "issue" else "issue or pull request", n)}]}
            if "hasIssuesEnabled" not in q["query"] and (out.get("data") or {}).get("repository"): del out["data"]["repository"]["hasIssuesEnabled"]
        except Exception as e:
            if self.headers.get("GraphQL-Features"): print("FAKE", repr(e), q["query"][:300], file=sys.stderr, flush=True)
            out = {"errors": [{"message": "fake: " + type(e).__name__}] + [{"message": "two <b>"}, "three"][:len(q["query"]) % 3]}
        if "MUTATION" in os.environ and re.search(r"^\s*mutation", q["query"]): print("MUTATION SENT", file=sys.stderr, flush=True)
        self.send(200, self.dump(out, r))

    def blob(self):
        """Where GitHub keeps logs: another host, which must not see the token."""
        if self.headers["Authorization"]: print("TOKEN SENT TO ANOTHER HOST", file=sys.stderr, flush=True); return self.send(400, b"no")
        repo, kind, n = re.fullmatch(r"/blob/([^/]+/[^/]+)/actions/(runs|jobs)/(\d+)/logs.*", self.path).groups(); r = rng("logs", repo, kind, n)
        if kind == "jobs": return self.send(200, log_text(r), "text/plain") if r.random() < .8 else self.send(404, b"<Error>gone</Error>", "application/xml")
        k = r.random()
        if k < .05: return self.send(404, b"<Error>gone</Error>", "application/xml")
        if k < .08: return self.send(200, b"not a zip", "application/zip")
        self.send(200, run_zip(repo, int(n)), "application/zip")

    def fail(self, r, scopes, extra=()):
        """A refusal as GitHub words them, or something in between that isn't JSON."""
        k = r.randrange(7)
        if k == 0: return self.send(502, b"<html>bad gateway</html>", "text/html")
        if k == 1: return self.send(401, b'{"message":"Bad credentials","documentation_url":"https://docs"}')
        if k == 2: return self.send(403, b'{"message":"API rate limit exceeded\\nfor user <b>"}', headers=scopes + [("X-GitHub-SSO", "required; url=https://github.com/orgs/o/sso?x=1")])
        if k == 3: return self.send(200, r.choice([b"<html>sign in</html>", b'{"a":tru}']), "application/json")
        if k == 4: return self.send(422, b'{"message":"Validation Failed","errors":[{"message":"The listed \\"x\\" cannot be searched","resource":"Search","field":"q","code":"invalid"}]}', headers=scopes)
        return self.send(404, b'{"message":"Not Found","documentation_url":"https://docs"}', headers=scopes)

    def actions(self, repo, what, q, r, p, scopes):
        w = rng("workflows", repo); many = w.choice([0, 1, 3, 5, 100, 130])
        flows = [{"id": 100 + i, "name": w.choice(["CI", "ci", "Release", "Déploy", "a, b", text(w, 2), ""]) if i % 3 else "CI %d" % i, "path": ".github/workflows/w%d.yml" % i, "state": w.choice(["active"] * 4 + ["disabled_manually", "disabled_inactivity", "deleted"]), "created_at": "2020-01-10T23:10:37.000Z"} for i in range(many)]
        def one(r, i):
            done = r.random() < .8
            return {"id": 10**10 + i, "name": text(r, 2), "display_title": r.choice(["", text(r, 6)]), "head_branch": r.choice([None, "main", "b x/é"]), "head_sha": "%040x" % r.getrandbits(160), "created_at": when(r), "updated_at": when(r), "run_started_at": maybe(r, when(r)), "run_attempt": r.choice([1, 2]), "status": "completed" if done else r.choice(["queued", "in_progress", None]), "conclusion": r.choice(["success", "failure", "cancelled", "skipped"]) if done else None,
                    "event": "push", "run_number": r.randrange(9999), "workflow_id": 100 + r.randrange(max(1, many) + 2), "html_url": "https://github.com/%s/actions/runs/%d" % (repo, i), "jobs_url": "https://api.github.com/repos/%s/actions/runs/%d/jobs" % (repo, 10**10 + i), "head_repository": r.choice([None, {"name": repo.split("/")[1], "owner": {"login": repo.split("/")[0]}}]), "head_commit": {"id": "%040x" % r.getrandbits(160), "message": text(r), "timestamp": when(r), "author": {"name": "Ada", "email": "a@b"}}, "pull_requests": []}
        if r.random() < .07: return self.fail(r, scopes)
        if what == "workflows":
            n, per = int(q["page"][0]), int(q["per_page"][0]); return self.send(200, self.dump({"total_count": many, "workflows": flows[(n - 1) * per:n * per]}, r))
        m = re.fullmatch(r"workflows/([^/]+)", what)
        if m:
            f = [x for x in flows if m[1] in (str(x["id"]), x["path"].rsplit("/", 1)[1])]
            return self.send(200, self.dump(f[0], r)) if f else self.send(404, b'{"message":"Not Found","documentation_url":"https://docs"}', headers=scopes)
        if re.fullmatch(r"(workflows/\d+/)?runs", what):
            total = rng("runs", repo, what, q.get("branch")).choice([0, 1, 4, 30, 100, 101, 240]); per = int(q["per_page"][0]); n = int(q.get("page", ["1"])[0]); go = "https://api.github.com%s?per_page=%d&page=%%d" % (p, per)
            links = [("Link", '<%s>; rel="next", <%s>; rel="last"' % (go % (n + 1), go % 9))] if n * per < total else []
            return self.send(200, self.dump({"total_count": total, "workflow_runs": [one(rng("run", repo, i), i) for i in range((n - 1) * per, min(total, n * per))]}, r), headers=links)
        m = re.fullmatch(r"runs/(\d+)", what)
        if m: x = one(rng("run", repo, int(m[1])), int(m[1]) % 10**10); x["workflow_id"] = r.choice([100, 100, 101, x["workflow_id"]]); return self.send(200, self.dump(x, r))
        m = re.fullmatch(r"jobs/(\d+)", what)
        if m: return self.send(200, self.dump(job(repo, (int(m[1]) - 5 * 10**10) // 1000 + 10**10, int(m[1]) % 1000), r))
        m = re.fullmatch(r"(runs|jobs)/(\d+)/logs", what)
        if m: return self.send(302, b"", headers=[("Location", "https://logs.blob.test/blob/%s/actions/%s?sig=SECRET" % (repo, what))])
        m = re.fullmatch(r"runs/(\d+)/jobs", what)
        if m:
            total = rng("jobs", repo, m[1]).choice([0, 1, 3, 120]); n = int(q.get("page", ["1"])[0]); links = [("Link", '<https://api.github.com%s?per_page=100&page=%d>; rel="next"' % (p, n + 1))] if n * 100 < total else []
            return self.send(200, self.dump({"total_count": total, "jobs": [job(repo, int(m[1]), i) for i in range((n - 1) * 100, min(total, n * 100))]}, r), headers=links)
        return self.send(404, b'{"message":"Not Found"}')

    def search(self, q, r, scopes):
        if r.random() < .12: return self.fail(r, scopes)
        s = rng("search", q.get("q", [""])[0]); total = s.choice([0, 1, 7, 100, 130, 250]); per, n = [int(x) if x.isdigit() and x != "0" else d for x, d in ((q.get("per_page", [""])[0], 30), (q.get("page", [""])[0], 1))]
        def user(r): return {"login": r.choice(["ada", "bot[bot]"]), "node_id": r.choice(["U_1", ""]), "type": r.choice(["User", "Bot"]), "html_url": "https://github.com/ada", "site_admin": False}
        def item(r, i):
            pull = r.random() < .5
            x = {"node_id": "I_%d" % i, "number": i + 1, "title": r.choice([text(r, 6), "  two  spaces\n and\ttab ", "x"]), "user": user(r), "assignees": [user(r) for _ in range(r.randrange(3))], "author_association": r.choice(["NONE", "MEMBER"]), "body": maybe(r, text(r, 20)), "closed_at": maybe(r, when(r)), "comments": r.randrange(9), "created_at": when(r), "updated_at": when(r), "labels": [{"color": "ff0000", "description": maybe(r, "d"), "node_id": "L", "name": r.choice(["bug", "a b", "é"]), "id": 1} for _ in range(r.randrange(3))],
                 "locked": r.random() < .2, "repository_url": "https://api.github.com/repos/o%d/r-%d" % (r.randrange(3), r.randrange(3)), "state": r.choice(["open", "closed"]), "state_reason": None, "html_url": "https://github.com/o/r/issues/%d" % i, "status": {"id": 1, "name": "Todo"}, "type": maybe(r, {"id": 5, "name": "Bug"}), "milestone": None}
            if pull: x.update(draft=r.random() < .3, pull_request={"html_url": "https://github.com/o/r/pull/%d" % i, "merged_at": maybe(r, when(r))})
            return x
        go = "https://api.github.com/search/issues?q=x&per_page=%d&page=%d"; links = [("Link", "<%s>; rel=\"next\"" % (go % (per, n + 1)))] if n * per < total else []
        self.send(200, self.dump({"total_count": total, "incomplete_results": False, "items": [item(rng("found", q.get("q", [""])[0], i), i) for i in range((n - 1) * per, min(total, n * per))]}, r), headers=links)

    def do_GET(self):
        if self.path.startswith("/blob/"): return self.blob()
        u = urlsplit(self.path); q = parse_qs(u.query); r = rng(self.path, self.headers.get("Accept")); p = u.path; self.count(1, 0)
        if self.headers["Authorization"] != "token gho_madeup": return self.send(401, b'{"message":"Bad credentials"}')
        scopes = [("X-OAuth-Scopes", "repo, workflow"), ("X-Accepted-OAuth-Scopes", r.choice(["", "repo", "public_repo, repo"]))]
        m = re.fullmatch(r"/repos/([^/]+/[^/]+)/readme", p)
        if m:
            import base64
            r = rng("readme", m[1], q.get("ref")); k = r.random()
            if k < .2 or m[1].endswith("/none"): return self.send(404, b'{"message":"Not Found"}', headers=scopes)
            if k < .28: return self.send(r.choice([403, 500]), b'{"message":"No"}', headers=scopes)
            body = ("# " + text(r, 3) + "\n\n\x1b[31mred\x07 " + text(r, 30) + r.choice(["", "\n"])).encode() + (b"\xff bad" if k > .93 else b""); b = base64.b64encode(body).decode()
            return self.send(200, json.dumps({"name": "README.md", "content": "\n".join(b[i:i + 60] for i in range(0, len(b), 60)) + "\n", "encoding": "base64", "html_url": "https://github.com/x"}).encode(), headers=scopes)
        m = re.fullmatch(r"/repos/([^/]+/[^/]+)/check-runs/(\d+)/annotations", p)
        if m:
            r = rng("notes", m[1], m[2]); k = r.random()
            if k < .1: return self.send(404, b'{"message":"Not Found"}', headers=scopes)
            if k < .15: return self.send(403, b'{"message":"Resource not accessible"}', headers=scopes)
            if k < .17: return self.send(500, b'{"message":"No"}', headers=scopes)
            return self.send(200, self.dump([{"path": r.choice([".github", "src/a.go"]), "start_line": r.randrange(99), "annotation_level": r.choice(["failure", "warning", "notice"]), "message": r.choice([text(r, 5), "two\nlines", ""])} for _ in range(small(r))], r), headers=scopes)
        m = re.fullmatch(r"/repos/([^/]+/[^/]+)/actions/runs/(\d+)/artifacts", p)
        if m:
            r = rng("files", m[1], m[2]); n = r.choice([0, 0, 1, 3, 130]); at = int(q.get("page", ["1"])[0]); more = [("Link", '<https://api.github.com%s?per_page=100&page=2>; rel="next"' % p)] if n > 100 * at else []
            if r.random() < .05: return self.send(500, b'{"message":"No"}', headers=scopes)
            return self.send(200, self.dump({"total_count": n, "artifacts": [{"name": text(r, 2), "size_in_bytes": 5, "expired": r.random() < .3} for _ in range(n)][100 * at - 100:100 * at]}, r), headers=scopes + more)
        m = re.fullmatch(r"/repos/([^/]+/[^/]+)/releases/(latest|tags/[^/]+|\d+)", p)
        if m:
            what = m[2].removeprefix("tags/").replace("%2F", "/").replace("%2f", "/"); n = 3 if what == "latest" else int(what) - 7 * 10**8 if what.isdigit() else int(re.sub(r"\D", "", what.split("@")[-1].split(".")[0]) or 99)
            x = release(m[1], n) if n < 40 else None
            if what == "latest" and rng("latest", m[1]).random() < .3 or x and what[0] in "vp" and (x["draft"] or x["tag_name"] != what): x = None
            # Only here: for a tag gh asks twice at once, and tells whichever failure came first.
            if what == "latest" and rng("latest", m[1], "bad").random() < .2: return self.send(500, b'{"message":"broken"}', headers=scopes)
            if x and x["draft"] and what.isdigit() and n % 3 == 0: return self.send(rng("no draft", m[1], n).choice([401, 403, 404, 422, 500, 502]), b'{"message":"No"}', headers=scopes)
            return self.send(200, self.dump(x, r), headers=scopes) if x else self.send(404, b'{"message":"Not Found","documentation_url":"https://docs"}', headers=scopes)
        m = re.fullmatch(r"/repos/([^/]+)/([^/]+)/pulls/(\d+)", p)
        if m and "diff" in self.headers["Accept"] or m and "patch" in self.headers["Accept"]:
            if int(m[3]) >= 900000: return self.send(404, b'{"message":"Not Found","documentation_url":"https://docs"}', headers=scopes)
            if int(m[3]) % 37 == 3: return self.send(406, b'{"message":"Sorry, the diff exceeded the maximum number of lines (20000)","errors":[{"resource":"PullRequest","field":"diff","code":"too_large"}],"status":"406"}', headers=scopes)
            names = ["src/a.go", "docs/b b/read me.md", "x b/y.txt", '"b/\\303\\251.txt"', "a.b/c"]
            out = "".join("diff --git %s %s\nindex 1..2 100644\n--- a/x\n+++ b/x\n@@ -1 +1 @@\n-%s\n+%s\n diff --git a/no b/no\n" % (n if n[0] == '"' else "a/" + n, n if n[0] == '"' else "b/" + n, "old", r.choice(["new", "naïve", "tab\t", "cr\r"] + ["\x1b[1m"] * (int(m[3]) % 7 == 0))) for n in r.sample(names, r.randrange(1, 5)))
            return self.send(200, out.encode(), "application/vnd.github.v3.diff; charset=utf-8")
        if p == "/event-subscriptions":
            n = int(os.environ.get("EVENTS", "200")); return self.send(n, b'{"subscriptions":[]}' if n == 200 else b'{"message":"no"}')
        if p.startswith("/fake/dots/"): return self.send(303, b"{}", headers=[("Location", "https://api.github.com" + ["/a/../fake/any/1", "/fake/./any/2?x=/../y", "/fake/any/3/..", "/../fake/any/4", "/fake/any/x/../../any/.", "/fake//../any/5", "/fake/any/..."][int(p.rsplit("/", 1)[1]) % 7])])
        if p == "/fake/twice": return self.send(200, b'{"a":1}', headers=[("Content-Length", "3")])
        if p == "/fake/nul": return self.send(200, b'{"a":1}', headers=[("X-Odd", "a\0b")])
        if p == "/fake/204": return self.send(204, b"")
        if p == "/fake/text": return self.send(200, text(r, 40).replace("\x1b", "").encode(), "text/plain; charset=utf-8")
        if p == "/fake/esc": return self.send(200, b"x \x1b[31m y", "text/plain")
        if p == "/fake/bin": return self.send(200, r.randbytes(3000).replace(b"\x1b", b"."), "application/octet-stream")
        if p == "/fake/empty": return self.send(200, b"", "application/json")
        if p == "/fake/broken": return self.send(200, b'{"a": [1, 2', "application/json")
        if p == "/fake/badutf": return self.send(200, b'{"a": "\xff\xfe"}')
        if p.startswith("/fake/large/"):
            # Over a megabyte, with things to clean at every place where a piece may end.
            odd = ["\\u001b", "\\\\u001b", "\\\\\\u009b", "\\u0000", "\x1b", "\u009b", "😀", "é", "\\n", "\\\\", "\\\"", "\\ud83d", "日本", "<b>", "x" * 40, "plain words here "]
            body = ('{"a":["' + '","'.join("".join(r.choice(odd) for _ in range(r.randrange(60))) for _ in range(5200 + r.randrange(3000))) + '"]}').encode()
            if "bad" in q: at = r.randrange(len(body)); body = body[:at] + b"\xff" + body[at:]
            return self.send(200, body)
        if p.startswith("/fake/cut/"):
            # Compressed, and the last bytes are missing: checksum, length or a part of them.
            part = json.dumps([text(r, 9) for _ in range(30000)], ensure_ascii=False).encode(); return self.send(200, gzip.compress(part, 1)[:-int(p.rsplit("/", 1)[1])], headers=[("Content-Encoding", "gzip")])
        if p.startswith("/fake/more/"): n = int(p.rsplit("/", 1)[1]); part = json.dumps(["plain text"] * (150000 if n % 2 else 50)).encode(); return self.send(200, gzip.compress(part, 6) + (b"\0" * (n // 2) if n < 100 else gzip.compress(b"[]")), headers=[("Content-Encoding", "gzip")])
        if p.startswith("/fake/deep/"): n = int(p.rsplit("/", 1)[1]); return self.send(404, b"[" * n + b"1" + b"]" * n)
        if p == "/fake/moved": return self.send(301, b'{"message":"Moved Permanently"}', headers=[("Location", "https://api.github.com/fake/any/%s" % u.query)])
        if p.startswith("/fake/status/"):
            n = int(p.rsplit("/", 1)[1]); body = r.choice([["a", {"b": 1}], None, "text", {"Message": "In capitals", "ERRORS": [{"Message": "x"}]}, {"errors": [{"message": "one"}, {}, "three"]}, {"message": "Not Found", "documentation_url": "u", "status": str(n)}, {"message": "Validation <Failed>\nx", "errors": [{"resource": "Search", "code": "invalid"}]}, {"message": "No commit found for SHA: x"}, {"errors": ["one", {"message": "two"}]}, {"message": "", "errors": "text"}, {"other": 1}])
            return self.send(n, self.dump(body, r), headers=scopes)
        if p.startswith("/fake/scope"): return self.send(404, b'{"message":"Not Found"}', headers=[("X-OAuth-Scopes", "gist"), ("X-Accepted-OAuth-Scopes", "repo")])
        if p.startswith("/fake/html"): return self.send(502, b"<html>bad gateway</html>", "text/html")
        if p.startswith("/fake/pages/"):
            total = int(p.rsplit("/", 1)[1]); per = int(q.get("per_page", ["30"])[0]); n = int(q.get("page", ["1"])[0]); last = max(1, -(-total // per))
            items = [{"n": i, "t": text(rng("item", i))} for i in range((n - 1) * per, min(total, n * per))]
            links = [("Link", ", ".join(['<https://api.github.com%s?per_page=%d&page=%d>; rel="%s"' % (p, per, k, w) for k, w in ([(n - 1, "prev")] if n > 1 else []) + ([(n + 1, "next"), (last, "last")] if n < last else []) + ([(1, "first")] if n > 1 else [])]))] if last > 1 else []
            return self.send(200, self.dump(items if "wrap" not in q else {"total": total, "items": items}, r), headers=links)
        m = re.fullmatch(r"/repos/([^/]+/[^/]+)/actions/(.*)", p)
        if m: return self.actions(m[1], m[2], q, r, p, scopes)
        if p == "/search/issues": return self.search(q, r, scopes)
        if p.startswith("/repos/") and r.random() < .03: return self.send(404, b'{"message":"Not Found","documentation_url":"https://docs"}', headers=scopes)
        doc = anything(r) if p.startswith("/fake/any") else {"id": r.randrange(10**9), "name": text(r), "items": [anything(r) for _ in range(5)], "user": {"login": "ada"}, "body": text(r, 40), "commit": {"message": text(r), "author": {"date": when(r)}}, "content": "aGVsbG8g8J+YgA=="}
        body = self.dump(doc, r)
        # Control characters written as escapes, and half pairs, which the sanitizer rewrites.
        if r.random() < .3: body = body.replace(b"fix", r.choice([b"\\u001b", b"\\\\u001b", b"\\u0000x", b"\\u009b", b"\\ud83d", b"\\u001C", b"\\u2028", b"\\/"]))
        self.send(200, body)


class Server(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True; request_queue_size = 256
    def get_request(self): c, _ = super().get_request(); return c, ("unix", 0)
    def handle_error(self, *a):
        if not isinstance(sys.exc_info()[1], (BrokenPipeError, ConnectionResetError)): super().handle_error(*a)


class TlsServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    """The same over TLS on port 443, for the whole path. Idle connections are dropped quickly."""
    daemon_threads = True; request_queue_size = 256; allow_reuse_address = True; allow_reuse_port = True
    def finish_request(self, c, a): Handler.timeout = 1.5; Handler(self.tls.wrap_socket(c, server_side=True), a, self)
    handle_error = lambda self, *a: None


if __name__ == "__main__" and sys.argv[1] == "--tls":
    import ssl
    TlsServer.tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); TlsServer.tls.load_cert_chain(sys.argv[2])
    TlsServer(("127.0.0.1", 443), Handler).serve_forever()
elif __name__ == "__main__" and sys.argv[1] == "--many":
    # A socket for each call, `FOLDER/s0` and on, so that `FOLDER/tally` can say who asked for what.
    import threading; folder = sys.argv[2]; tally = os.open(folder + "/tally", os.O_CREAT | os.O_WRONLY | os.O_APPEND)
    for i in range(int(sys.argv[3])): s = Server("%s/s%d" % (folder, i), Handler); s.tally, s.name = tally, str(i); threading.Thread(target=s.serve_forever, daemon=True).start()
    open(folder + "/ready", "w").close(); threading.Event().wait()
elif __name__ == "__main__":
    path = sys.argv[1]
    if os.path.exists(path): os.unlink(path)
    Server(path, Handler).serve_forever()

"""The made-up GitHub for measuring: replies shaped and sized like real ones, made once and then sent from memory.
Started by test/with_tls.sh as `server.py --tls CERTIFICATE`. The sizes come from the address, or from the pull
request's number: 50012 has 50 comments, reviews, checks and files."""
import gzip, io, json, os, random, re, socketserver, ssl, sys, threading
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../test"); sys.argv, args = sys.argv[:1], sys.argv[1:]
import fake_github as fake
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlsplit
WORDS = "the a to of in is this that fix when we add test for with error run on it be not value build should file call from now after review check change return line".split() + ["`parse()`", "naïve", "it's", "v2.1", "<br>", "&", "\n\n", "- [x]", "\"quoted\"", "👍", "https://example.com/x/y?z=1"]
known = set(); PULL = re.compile(r"/repos/o/r/pulls/(\d+)"); ISSUE = re.compile(r"/repos/o/r/issues/(\d+)(/comments)?"); REVIEWS = re.compile(r"/repos/o/r/pulls/\d+/(reviews|comments|commits)"); CHECKS = re.compile(r"/repos/o/r/commits/([0-9a-f]+)/(check-runs|status|statuses)")
sizes = [5]; lock = threading.Lock(); kept, price = {}, {}
asked = os.open(os.environ["ASKED"], os.O_CREAT | os.O_WRONLY | os.O_APPEND) if os.environ.get("ASKED") else 0  # what was asked for, a line each


def words(r, n): return " ".join(r.choice(WORDS) for _ in range(n))
def text(r, n=4, plain=False): return words(r, 5 if n <= 6 else int(min(600, r.lognormvariate(3.5, 1)) + 3))
fake.text = text; fake.size = lambda r: sizes[0]; fake.small = lambda r: 2; fake.thing.__wrapped__.__defaults__ = (None, fake.size)


def user(r): n = r.choice(["ada", "grace-h", "linus", "x1"]); u = "https://api.github.com/users/" + n; return {"login": n, "id": r.randrange(10**8), "node_id": "MDQ6VXNlcj%d" % r.randrange(10**6), "avatar_url": "https://avatars.githubusercontent.com/u/1?v=4", "gravatar_id": "", "url": u, "html_url": "https://github.com/" + n, **{k + "_url": u + "/" + k for k in ("followers", "following", "gists", "starred", "subscriptions", "organizations", "repos", "events", "received_events")}, "type": "User", "site_admin": False}


def repo(r): u = "https://api.github.com/repos/o/r"; return {"id": r.randrange(10**9), "node_id": "R_kg%d" % r.randrange(10**9), "name": "r", "full_name": "o/r", "private": False, "owner": user(r), "html_url": "https://github.com/o/r", "description": words(r, 9), "fork": False, "url": u, **{k + "_url": u + "/" + k + "{/x}" for k in "forks keys collaborators teams hooks issue_events events assignees branches tags blobs git_tags git_refs trees statuses languages stargazers contributors subscribers subscription commits git_commits comments issue_comment contents compare merges archive downloads issues pulls milestones notifications labels releases deployments".split()}, "created_at": fake.when(r), "pushed_at": fake.when(r), "size": r.randrange(10**6), "stargazers_count": r.randrange(10**5), "language": "Go", "has_issues": True, "archived": False, "license": {"key": "mit", "name": "MIT License", "spdx_id": "MIT", "url": "https://api.github.com/licenses/mit", "node_id": "L_1"}, "topics": ["cli", "git"], "visibility": "public", "default_branch": "main", "score": 1.0}


def pull(r, i): s = lambda: {"label": "o:b", "ref": words(r, 1), "sha": fake.oid(r), "user": user(r), "repo": repo(r)}; return {"url": "https://api.github.com/repos/o/r/pulls/%d" % i, "id": r.randrange(10**10), "number": i, "state": r.choice(["open", "closed"]), "locked": False, "title": words(r, 7), "user": user(r), "body": text(r, 9), "created_at": fake.when(r), "merged_at": fake.maybe(r, fake.when(r)), "assignees": [user(r)], "labels": [{"id": 1, "node_id": "LA_1", "url": "https://api.github.com/repos/o/r/labels/x", "name": r.choice(["bug", "docs"]), "color": "d73a4a", "default": True, "description": words(r, 5)} for _ in range(2)], "milestone": None, "draft": r.random() < .2, "head": s(), "base": s(), "_links": {k: {"href": "https://api.github.com/repos/o/r/pulls/%d/%s" % (i, k)} for k in ("self", "html", "issue", "comments", "statuses")}, "author_association": "MEMBER", "auto_merge": None}


def listing(n):
    """The open pull requests, newest first. REST and GraphQL list the same."""
    return fake.rng("the list").sample(range(1, 900), 120)[:n]


def field(o, name, args, v, before=fake.field):
    if o.get("__kind") == "repo" and name == "pullRequests": return fake.page([dict(fake.thing("o", "r", i, True, fake.small), state="OPEN") for i in listing(120)], args)
    return before(o, name, args, v)


fake.field = field


def whole(i, one=True):
    """Pull request `i` as REST gives it, with the title, state, author and text that GraphQL gives too."""
    known.add(i); sizes[0] = i // 1000; t = fake.thing("o", "r", i, True); r = fake.rng("rest", i); p = pull(r, i); w = "https://github.com/o/r/pull/%d" % i
    login = (t["author"] or {"login": "ghost"})["login"]; u = lambda n: dict(user(r), login=n, url="https://api.github.com/users/" + n, html_url="https://github.com/" + n)
    p.update(node_id=t["id"], html_url=w, diff_url=w + ".diff", patch_url=w + ".patch", issue_url="https://api.github.com/repos/o/r/issues/%d" % i, commits_url=p["url"] + "/commits", review_comments_url=p["url"] + "/comments", review_comment_url=p["url"] + "/comments{/number}", comments_url="https://api.github.com/repos/o/r/issues/%d/comments" % i, statuses_url="https://api.github.com/repos/o/r/statuses/" + t["headRefOid"],
             title=t["title"], body=t["body"], state="open" if t["state"] == "OPEN" else "closed", user=u(login), created_at=t["createdAt"], updated_at=t["updatedAt"], closed_at=t["closedAt"], merged_at=t["mergedAt"] if t["state"] == "MERGED" else None, merge_commit_sha=None, draft=t["isDraft"], requested_reviewers=[], requested_teams=[], assignee=None, active_lock_reason=None)
    p["head"].update(ref=t["headRefName"], sha=t["headRefOid"], label="o:" + t["headRefName"]); p["base"].update(ref=t["baseRefName"], sha=t["baseRefOid"], label="o:" + t["baseRefName"])
    if not one: p["state"] = "open"
    if one: p.update(merged=t["state"] == "MERGED", mergeable=True, rebaseable=True, mergeable_state="clean", merged_by=None, comments=len(t["comments"]), review_comments=0, maintainer_can_modify=False, commits=len(t["commits"]), additions=t["additions"], deletions=t["deletions"], changed_files=t["changedFiles"])
    return p


def rest_comment(c, i): n = (c["author"] or {"login": "ghost"})["login"]; r = fake.rng(c["id"]); u = "https://api.github.com/repos/o/r/issues/comments/" + c["id"][3:]; return {"url": u, "html_url": c["url"], "issue_url": "https://api.github.com/repos/o/r/issues/%d" % i, "id": int(c["id"][3:]), "node_id": c["id"], "user": dict(user(r), login=n, html_url="https://github.com/" + n), "created_at": c["createdAt"], "updated_at": c["createdAt"], "body": c["body"], "author_association": c["authorAssociation"]}


def rest_checks(i):
    """The check runs and statuses of a pull request's last commit."""
    sizes[0] = i // 1000; t = fake.thing("o", "r", i, True); runs, states = [], []
    for k, c in enumerate(((t["commits"][-1]["commit"].get("statusCheckRollup") or {}).get("contexts")) or []):
        if c["__typename"] == "CheckRun": runs.append({"id": k + 1, "node_id": "CR_%d" % k, "head_sha": t["headRefOid"], "name": c["name"], "status": c["status"].lower(), "conclusion": (c["conclusion"] or "").lower() or None, "started_at": c["startedAt"], "completed_at": c["completedAt"], "html_url": "https://github.com/o/r/runs/%d" % k, "url": "https://api.github.com/repos/o/r/check-runs/%d" % k, "details_url": c["detailsUrl"], "external_id": "", "output": {"title": None, "summary": None, "text": None, "annotations_count": 0, "annotations_url": "https://api.github.com/x"}, "check_suite": {"id": 1}, "app": None, "pull_requests": []})
        else: states.append({"id": k + 1, "node_id": "S_%d" % k, "url": "https://api.github.com/x", "context": c["context"], "state": c["state"].lower(), "target_url": c["targetUrl"], "description": c["description"], "created_at": c["createdAt"], "updated_at": c["createdAt"], "avatar_url": "https://x.test/a"})
    return runs, states


def diff(r, kb):
    out = []; n = 0
    while n < kb * 1024:
        f = "src/%s/%d.go" % (r.choice(["api", "cmd", "pkg"]), r.randrange(999)); out.append("diff --git a/%s b/%s\nindex %s..%s 100644\n--- a/%s\n+++ b/%s\n@@ -1,40 +1,40 @@\n" % (f, f, fake.oid(r)[:7], fake.oid(r)[:7], f, f) + "".join(r.choice(" +-") + "\t" + words(r, 9).replace("\n", "") + "\n" for _ in range(r.randrange(20, 200)))); n += len(out[-1])
    return "".join(out).encode()


class Handler(fake.Handler):
    cost = 0

    def send(self, status, body, kind="application/json; charset=utf-8", headers=()):
        self.send_response(status); self.send_header("Content-Type", kind); [self.send_header(k, x) for k, x in list(headers) + [("X-GitHub-Request-Id", "A:B"), ("X-RateLimit-Remaining", "4999"), ("Cache-Control", "private, max-age=60"), ("Vary", "Accept, Authorization, Accept-Encoding")]]
        if "gzip" in self.headers.get("Accept-Encoding", "") and len(body) > 200: body = gzip.compress(body, 6); self.send_header("Content-Encoding", "gzip")
        if len(body) > 30000: self.send_header("Transfer-Encoding", "chunked"); self.end_headers(); self.wfile.write(b"".join(b"%x\r\n%s\r\n" % (len(c), c) for c in (body[i:i + 16384] for i in range(0, len(body), 16384))) + b"0\r\n\r\n")
        else: self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def dump(self, x, r): return json.dumps(x, ensure_ascii=False, separators=(",", ":")).encode()

    def once(self, key, make):
        with lock:
            if key not in kept: real, self.wfile = self.wfile, io.BytesIO(); make(); self.flush_headers(); kept[key] = self.wfile.getvalue(); self.wfile = real
        if asked: os.write(asked, b"%s %s %d\n" % (self.command.encode(), self.path.encode(), self.cost))
        self.connection.sendall(kept[key])

    def count(self, *a): pass

    def parse_request(self):
        # Some clients say Bearer, or `token` with a capital.
        ok = super().parse_request(); a = self.headers.get("Authorization", "") if ok else ""
        if ok and os.environ.get("HEADERS"): open(os.environ["HEADERS"], "a").write("%s %s %s\n" % (self.command, self.path, self.headers.items()))
        if a.split(" ")[-1] == "gho_madeup" and a != "token gho_madeup": self.headers.replace_header("Authorization", "token gho_madeup")
        return ok

    def do_POST(self):
        raw = self.rfile.read(int(self.headers["Content-Length"])); key = (raw, self.headers.get("Accept-Encoding"))
        if key in kept: self.cost = price[raw]; return self.once(key, None)
        ask = json.loads(raw); v = ask.get("variables") or {}; n = next((x for x in v.values() if isinstance(x, int) and x >= 1000), 5000)
        q = fake.Doc(ask["query"]); self.cost = price[raw] = max(1, round(fake.points(q, q.op, v) / 100))
        def make(): sizes[0] = 40 if b"pullRequests(" in raw else n // 1000; real, self.rfile = self.rfile, io.BytesIO(raw); super(Handler, self).do_POST(); self.rfile = real
        self.once(key, make)

    def do_GET(self):
        u = urlsplit(self.path); q = {k: x[0] for k, x in parse_qs(u.query).items()}; r = fake.rng(u.path, u.query)
        def make():
            if u.path == "/repos/o/r": self.send(200, self.dump(repo(r), r))
            elif u.path == "/user": self.send(200, self.dump(dict(user(r), login="ada", name="Ada"), r))
            elif u.path == "/repos/o/r/pulls" and "last" not in q and int(q.get("per_page", 30)) <= 30 or u.path == "/repos/o/r/pulls" and "last" not in q and ("state" in q or "sort" in q or "direction" in q):
                # A page as `pr list` sees it.
                per = int(q.get("per_page", 30)); at = "<https://api.github.com/repos/o/r/pulls?%s&page=%%d>; rel=\"%%s\"" % "&".join("%s=%s" % z for z in q.items() if z[0] != "page")
                self.send(200, self.dump([whole(i, False) for i in listing(120)[per * (int(q.get("page", 1)) - 1):per * int(q.get("page", 1))]], r), headers=[("Link", at % (int(q.get("page", 1)) + 1, "next") + ", " + at % (-(-120 // per), "last"))] if per * int(q.get("page", 1)) < 120 else [])
            elif PULL.fullmatch(u.path) and not any(x in self.headers.get("Accept", "") for x in ("diff", "patch")): self.send(200, self.dump(whole(int(PULL.fullmatch(u.path)[1])), r))
            elif ISSUE.fullmatch(u.path):
                m = ISSUE.fullmatch(u.path); i = int(m[1]); sizes[0] = i // 1000; t = fake.thing("o", "r", i, None if m[2] is None else True)
                if m[2] is None:
                    x = whole(i, False); t = fake.thing("o", "r", i, None); [x.pop(k) for k in ("head", "base", "_links", "auto_merge", "draft", "merged_at", "requested_reviewers", "requested_teams")]
                    self.send(200, self.dump(dict(x, title=t["title"], body=t["body"], state="open" if t["state"] == "OPEN" else "closed", comments=len(t["comments"]), repository_url="https://api.github.com/repos/o/r", labels_url="https://api.github.com/x{/name}", events_url="https://api.github.com/x", html_url="https://github.com/o/r/issues/%d" % i), r))
                else:
                    per, page = int(q.get("per_page", 30)), int(q.get("page", 1)); cs = fake.thing("o", "r", i, None if "issue" in q else True)["comments"]; part = cs[(page - 1) * per:page * per]
                    self.send(200, self.dump([rest_comment(c, i) for c in part], r), headers=[("Link", "<https://api.github.com%s?per_page=%d&page=%d>; rel=\"next\"" % (u.path, per, page + 1))] if page * per < len(cs) else [])
            elif REVIEWS.fullmatch(u.path): self.send(200, b"[]")
            elif CHECKS.fullmatch(u.path):
                m = CHECKS.fullmatch(u.path); i = next((x for x in known if fake.thing("o", "r", x, True)["headRefOid"].startswith(m[1])), None) or int(q.get("n", 5012)); runs, states = rest_checks(i); per, page = int(q.get("per_page", 30)), int(q.get("page", 1))
                if m[2] == "check-runs": self.send(200, self.dump({"total_count": len(runs), "check_runs": runs[(page - 1) * per:page * per]}, r), headers=[("Link", "<https://api.github.com%s?per_page=%d&page=%d>; rel=\"next\"" % (u.path, per, page + 1))] if page * per < len(runs) else [])
                else: self.send(200, self.dump({"state": "success", "sha": m[1], "total_count": len(states), "statuses": states[(page - 1) * per:page * per], "url": "https://api.github.com/x", "commit_url": "https://api.github.com/x", "repository": repo(r)} if m[2] == "status" else states[(page - 1) * per:page * per], r))
            elif u.path == "/repos/o/r/pulls":
                n, per, last = int(q.get("page", 1)), int(q.get("per_page", 30)), int(q.get("last", 1)); at = "<https://api.github.com/repos/o/r/pulls?per_page=%d&last=%d&page=%%d>; rel=\"%%s\"" % (per, last)
                self.send(200, self.dump([pull(r, n * 1000 + i) for i in range(per)], r), headers=[("Link", ", ".join([at % (n + 1, "next"), at % (last, "last")]))] if n < last else [])
            elif u.path.startswith("/repos/o/r/pulls/") and "diff" in self.headers["Accept"]: self.send(200, diff(r, int(u.path.rsplit("/", 1)[1]) // 1000), "application/vnd.github.v3.diff; charset=utf-8")
            else: super(Handler, self).do_GET()
        self.once((self.path, self.headers.get("Accept"), self.headers.get("Accept-Encoding")), make)


class Server(fake.TlsServer):
    def finish_request(self, c, a): c.setsockopt(6, 1, 1); Handler.timeout = 3; Handler(self.tls.wrap_socket(c, server_side=True), a, self)


Server.tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); Server.tls.load_cert_chain(args[1]); Server(("127.0.0.1", 443), Handler).serve_forever()

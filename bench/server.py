"""The made-up GitHub for measuring: replies shaped and sized like real ones, made once and then sent from memory.
Started by test/with_tls.sh as `server.py --tls CERTIFICATE`. The sizes come from the address, or from the pull
request's number: 50012 has 50 comments, reviews, checks and files."""
import gzip, io, json, os, random, socketserver, ssl, sys, threading
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../test"); sys.argv, args = sys.argv[:1], sys.argv[1:]
import fake_github as fake
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlsplit
WORDS = "the a to of in is this that fix when we add test for with error run on it be not value build should file call from now after review check change return line".split() + ["`parse()`", "naïve", "it's", "v2.1", "<br>", "&", "\n\n", "- [x]", "\"quoted\"", "👍", "https://example.com/x/y?z=1"]
sizes = [5]; lock = threading.Lock(); kept = {}


def words(r, n): return " ".join(r.choice(WORDS) for _ in range(n))
def text(r, n=4, plain=False): return words(r, 5 if n <= 6 else int(min(600, r.lognormvariate(3.5, 1)) + 3))
fake.text = text; fake.size = lambda r: sizes[0]; fake.small = lambda r: 2; fake.thing.__wrapped__.__defaults__ = (None, fake.size)


def user(r): n = r.choice(["ada", "grace-h", "linus", "x1"]); u = "https://api.github.com/users/" + n; return {"login": n, "id": r.randrange(10**8), "node_id": "MDQ6VXNlcj%d" % r.randrange(10**6), "avatar_url": "https://avatars.githubusercontent.com/u/1?v=4", "gravatar_id": "", "url": u, "html_url": "https://github.com/" + n, **{k + "_url": u + "/" + k for k in ("followers", "following", "gists", "starred", "subscriptions", "organizations", "repos", "events", "received_events")}, "type": "User", "site_admin": False}


def repo(r): u = "https://api.github.com/repos/o/r"; return {"id": r.randrange(10**9), "node_id": "R_kg%d" % r.randrange(10**9), "name": "r", "full_name": "o/r", "private": False, "owner": user(r), "html_url": "https://github.com/o/r", "description": words(r, 9), "fork": False, "url": u, **{k + "_url": u + "/" + k + "{/x}" for k in "forks keys collaborators teams hooks issue_events events assignees branches tags blobs git_tags git_refs trees statuses languages stargazers contributors subscribers subscription commits git_commits comments issue_comment contents compare merges archive downloads issues pulls milestones notifications labels releases deployments".split()}, "created_at": fake.when(r), "pushed_at": fake.when(r), "size": r.randrange(10**6), "stargazers_count": r.randrange(10**5), "language": "Go", "has_issues": True, "archived": False, "license": {"key": "mit", "name": "MIT License", "url": None}, "topics": ["cli", "git"], "visibility": "public", "default_branch": "main", "score": 1.0}


def pull(r, i): s = lambda: {"label": "o:b", "ref": words(r, 1), "sha": fake.oid(r), "user": user(r), "repo": repo(r)}; return {"url": "https://api.github.com/repos/o/r/pulls/%d" % i, "id": r.randrange(10**10), "number": i, "state": r.choice(["open", "closed"]), "locked": False, "title": words(r, 7), "user": user(r), "body": text(r, 9), "created_at": fake.when(r), "merged_at": fake.maybe(r, fake.when(r)), "assignees": [user(r)], "labels": [{"id": 1, "name": r.choice(["bug", "docs"]), "color": "d73a4a", "default": True, "description": words(r, 5)} for _ in range(2)], "milestone": None, "draft": r.random() < .2, "head": s(), "base": s(), "_links": {k: {"href": "https://api.github.com/repos/o/r/pulls/%d/%s" % (i, k)} for k in ("self", "html", "issue", "comments", "statuses")}, "author_association": "MEMBER", "auto_merge": None}


def diff(r, kb):
    out = []; n = 0
    while n < kb * 1024:
        f = "src/%s/%d.go" % (r.choice(["api", "cmd", "pkg"]), r.randrange(999)); out.append("diff --git a/%s b/%s\nindex %s..%s 100644\n--- a/%s\n+++ b/%s\n@@ -1,40 +1,40 @@\n" % (f, f, fake.oid(r)[:7], fake.oid(r)[:7], f, f) + "".join(r.choice(" +-") + "\t" + words(r, 9).replace("\n", "") + "\n" for _ in range(r.randrange(20, 200)))); n += len(out[-1])
    return "".join(out).encode()


class Handler(fake.Handler):
    def send(self, status, body, kind="application/json; charset=utf-8", headers=()):
        self.send_response(status); self.send_header("Content-Type", kind); [self.send_header(k, x) for k, x in list(headers) + [("X-GitHub-Request-Id", "A:B"), ("X-RateLimit-Remaining", "4999"), ("Cache-Control", "private, max-age=60"), ("Vary", "Accept, Authorization, Accept-Encoding")]]
        if "gzip" in self.headers.get("Accept-Encoding", "") and len(body) > 200: body = gzip.compress(body, 6); self.send_header("Content-Encoding", "gzip")
        if len(body) > 30000: self.send_header("Transfer-Encoding", "chunked"); self.end_headers(); self.wfile.write(b"".join(b"%x\r\n%s\r\n" % (len(c), c) for c in (body[i:i + 16384] for i in range(0, len(body), 16384))) + b"0\r\n\r\n")
        else: self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def dump(self, x, r): return json.dumps(x, ensure_ascii=False, separators=(",", ":")).encode()

    def once(self, key, make):
        with lock:
            if key not in kept: real, self.wfile = self.wfile, io.BytesIO(); make(); self.flush_headers(); kept[key] = self.wfile.getvalue(); self.wfile = real
        self.connection.sendall(kept[key])

    def do_POST(self):
        raw = self.rfile.read(int(self.headers["Content-Length"])); v = json.loads(raw).get("variables") or {}; n = next((x for x in v.values() if isinstance(x, int) and x >= 1000), 5000)
        def make(): sizes[0] = n // 1000; real, self.rfile = self.rfile, io.BytesIO(raw); super(Handler, self).do_POST(); self.rfile = real
        self.once((raw, self.headers.get("Accept-Encoding")), make)

    def do_GET(self):
        u = urlsplit(self.path); q = {k: x[0] for k, x in parse_qs(u.query).items()}; r = fake.rng(u.path, u.query)
        def make():
            if u.path == "/repos/o/r": self.send(200, self.dump(repo(r), r))
            elif u.path == "/repos/o/r/pulls":
                n, per, last = int(q.get("page", 1)), int(q.get("per_page", 30)), int(q.get("last", 1)); at = "<https://api.github.com/repos/o/r/pulls?per_page=%d&last=%d&page=%%d>; rel=\"%%s\"" % (per, last)
                self.send(200, self.dump([pull(r, n * 1000 + i) for i in range(per)], r), headers=[("Link", ", ".join([at % (n + 1, "next"), at % (last, "last")]))] if n < last else [])
            elif u.path.startswith("/repos/o/r/pulls/") and "diff" in self.headers["Accept"]: self.send(200, diff(r, int(u.path.rsplit("/", 1)[1]) // 1000), "application/vnd.github.v3.diff; charset=utf-8")
            else: super(Handler, self).do_GET()
        self.once((self.path, self.headers.get("Accept"), self.headers.get("Accept-Encoding")), make)


class Server(fake.TlsServer):
    def finish_request(self, c, a): c.setsockopt(6, 1, 1); Handler.timeout = 3; Handler(self.tls.wrap_socket(c, server_side=True), a, self)


Server.tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); Server.tls.load_cert_chain(args[1]); Server(("127.0.0.1", 443), Handler).serve_forever()

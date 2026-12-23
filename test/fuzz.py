"""Feeds broken replies, settings, arguments and filters to our gh: `fuzz.py OURS [seconds] [seed]`.

The original is replaced by a program that says so, so every run must end in one of our own exits:
never a trap (101), a signal or a hang.
"""
import gzip, json, os, random, socket, subprocess, sys, tempfile, threading, time
from multiprocessing import Pool

ours = os.path.abspath(sys.argv[1]); seconds = float(sys.argv[2]) if len(sys.argv) > 2 else 40; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
d = tempfile.mkdtemp(prefix="gh-fuzz-")
__import__("shutil").copy(os.environ["MARK"], d + "/original")
PR = {"number": 5, "title": "t\\u001b é", "id": "PR_1", "__typename": "PullRequest", "author": {"login": "a", "id": "U", "name": "N"}, "createdAt": "2026-01-02T03:04:05Z", "headRefName": "b", "labels": {"nodes": [{"name": "x"}]},
      "comments": {"nodes": [{"body": "b", "createdAt": "2026-01-02T03:04:05Z", "reactionGroups": [{"content": "EYES", "users": {"totalCount": 2}}]}], "pageInfo": {"hasNextPage": True, "endCursor": "c"}},
      "statusCheckRollup": {"nodes": [{"commit": {"statusCheckRollup": {"contexts": {"nodes": [{"__typename": "CheckRun", "name": "n%d" % i, "status": "COMPLETED", "conclusion": "SUCCESS", "startedAt": "2026-01-0%dT00:00:00Z" % (i % 9 + 1), "completedAt": "2026-02-01T00:00:09Z"} for i in range(70)], "pageInfo": {"hasNextPage": False}}}}}]}}
DOCS = [{"data": {"repository": {"it": PR, "pullRequests": {"nodes": [PR, PR], "pageInfo": {"hasNextPage": False}}}, "node": PR, "search": {"nodes": [PR], "pageInfo": {}}}}, [{"a": 1e300, "b": [None, True, "x\ud83dy"]}] * 3, {"message": "m", "errors": [{"message": "x"}]}, "text", 12.5, None]
DIFF = b'diff --git a/x b/x\n--- a/x\n+++ b/x\n@@ -1 +1 @@\n-a\n+b\ndiff --git "a/\\303" "b/\\303"\ndiff --git b/ b/\n'
FILTERS = ['.[]|.a', '.. | numbers', '[.[]?|{a,b}]', '"\\(.a) \\(.b)"', '.[1:-1]', 'group_by(.a)|map(length)', 'test("a+")', 'gsub("(?<x>.)";"\\(.x)-")', '.a as $x|$x', 'reduce .[] as $i(0;.+1)', '@tsv', 'to_entries', 'splits("x")', 'sort_by(.b)|first', 'if . then 1 else 2 end', '.a//"z"', '@base64d', 'flatten', '.[-1:][0]', 'limit(2;.[])']
CMDS = [["api", "x"], ["api", "x", "--paginate"], ["api", "x", "--paginate", "--slurp"], ["pr", "view", "5", "-R", "o/r", "--json", "number,title,author,createdAt,labels"], ["pr", "view", "5", "-R", "o/r", "--json", "comments,statusCheckRollup"], ["pr", "checks", "5", "-R", "o/r"], ["pr", "checks", "5", "-R", "o/r", "--required", "--json", "name,state"],
        ["pr", "diff", "5", "-R", "o/r"], ["pr", "diff", "5", "-R", "o/r", "--name-only"], ["issue", "view", "5", "-R", "o/r", "--json", "comments,title,subIssues,parent"], ["api", "graphql", "-F", "n=5", "-f", "query=query($n:Int=1){a(b:[1,{c:\"\\u00e9\"}]) @x(y:2){...F ... on Z{q}}} fragment F on Y{k:l} # c"], ["pr", "list", "-R", "o/r", "--json", "number,comments", "-L", "3"], ["pr", "list", "-R", "o/r", "--json", "number", "--search", "x"]]
SPICE = [b"\0", b"\xff", b"\r\n", b"\r\n\r\n", b"{", b"}", b"[" * 500, b"]", b'"', b"\\", b"\\u00", b"\\ud83d", b"-", b"1e999", b"99999999999999999999", b"0" * 30, b":", b",", b"\x1b", b"\xc2\x80", b"\xe2\x80", b"null", b"true", b" ", b"\n"]
CONF = b"version: 1\nhttp_unix_socket: %s\n"; HOSTS = b"github.com:\n    oauth_token: gho_madeup\n    user: ada\n"


def bend(r, b, n=3):
    b = bytearray(b)
    for _ in range(r.randrange(n + 1)):
        i = r.randrange(len(b) + 1); k = r.randrange(5)
        if k == 0 and b: del b[i:i + r.choice([1, 2, 10, 1000])]
        elif k == 1: b[i:i] = r.choice(SPICE)
        elif k == 2 and i < len(b): b[i] = r.randrange(256)
        elif k == 3: b[i:i] = b[max(0, i - r.randrange(60)):i]
        elif k == 4 and i < len(b): b[i:] = b""
    return bytes(b)


def reply(r):
    body = r.choice([lambda: bend(r, json.dumps(r.choice(DOCS), ensure_ascii=r.random() < .5).encode("utf-8", "surrogatepass")), lambda: bend(r, DIFF)])()
    head = [b"HTTP/1.1 %d OK" % r.choice([200] * 8 + [204, 304, 301, 404, 422, 500, 99, 1000]), b"Content-Type: " + r.choice([b"application/json; charset=utf-8", b"application/json", b"text/plain", b""])]
    if r.random() < .3: body = gzip.compress(body, 1); body = bend(r, body, 1); head.append(b"Content-Encoding: gzip")
    if r.random() < .2: head.append(b"Link: " + bend(r, b'<https://api.github.com/x?page=2>; rel="next", <https://api.github.com/x?page=9>; rel="last"'))
    if r.random() < .1: head.append(b"Location: " + bend(r, b"https://api.github.com/y"))
    k = r.randrange(4)
    if k == 0:
        out, i = b"", 0
        while i < len(body): n = r.choice([1, 5, 300, 9000]); c = body[i:i + n]; out += b"%x\r\n%s\r\n" % (len(c), c); i += n
        head.append(b"Transfer-Encoding: chunked"); body = bend(r, out + b"0\r\n\r\n", 1)
    elif k < 3: head.append(b"Content-Length: %d" % (len(body) + r.choice([0] * 9 + [1, -1, 10**12])))
    return bend(r, b"\r\n".join(head) + b"\r\n\r\n", 1 if r.random() < .3 else 0) + body


def worker(w):
    r = random.Random(seed * 1000 + w); n = 0; end = time.time() + seconds; sys.setswitchinterval(.0002); w = "%s/%d" % (d, w); os.makedirs(w + "/c")
    s = socket.socket(socket.AF_UNIX); s.bind(w + "/s"); s.listen(64); now = {"r": random.Random(0)}

    def serve():
        while True:
            c, _ = s.accept()
            try:
                c.settimeout(1); c.recv(65536); b = reply(now["r"]); i = 0
                if now["r"].random() < .9: c.sendall(b)
                else:
                    while i < len(b): m = now["r"].choice([1, 3, 50, 5000]); c.sendall(b[i:i + m]); i += m
            except OSError: pass
            c.close()

    threading.Thread(target=serve, daemon=True).start()
    while time.time() < end:
        n += 1; key = r.random(); r2 = random.Random(key); now["r"] = random.Random(key + 1)
        conf, hosts = CONF % (w + "/s").encode(), HOSTS
        if r2.random() < .15: conf, hosts = bend(r2, conf), bend(r2, hosts)
        open(w + "/c/config.yml", "wb").write(conf); open(w + "/c/hosts.yml", "wb").write(hosts)
        cmd = [x.encode() for x in r2.choice(CMDS)]
        if r2.random() < .5 and b"diff" not in cmd: cmd += [b"--jq", bend(r2, r2.choice(FILTERS).encode()).replace(b"\0", b"")]
        if r2.random() < .1 or cmd[1] == b"graphql" and r2.random() < .7: i = r2.randrange(1, len(cmd)); cmd[i] = bend(r2, cmd[i]).replace(b"\0", b"")
        try: p = subprocess.run([ours] + cmd, env={"HOME": w, "GH_CONFIG_DIR": w + "/c", "BLOOD_GH_ORIGINAL": d + "/original", "PATH": "/usr/bin:/bin"}, capture_output=True, stdin=subprocess.DEVNULL, timeout=10); code = p.returncode; err = p.stderr
        except subprocess.TimeoutExpired: code, err = "hang", b""
        if code not in (0, 1, 8, 77): return n, (code, cmd, err[-300:], key, conf if conf != CONF % (w + "/s").encode() else b"", hosts if hosts != HOSTS else b"")
    return n, None


with Pool(28) as ex: got = ex.map(worker, range(28), 1)
print(sum(n for n, _ in got), "runs")
print(sum(b is not None for _, b in got), "workers stopped early")
for b in [b for _, b in got if b][:4]:
    if b: print("BAD exit %s\n  %r\n  %r\n  key %r %r %r" % b)
sys.stdout.flush(); os._exit(any(b for _, b in got))

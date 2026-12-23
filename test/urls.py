"""Redirects and next pages that point elsewhere: `urls.py OURS GH MARK [seed] [count]`.

A made-up server plays every host. Checks that our own requests carry the token only to
api.github.com and never after leaving it, and that hosts, paths, tokens and output equal gh's
whenever we answer. MARK stands in for the original, so nothing gh sends is mistaken for ours.
"""
import json, os, random, re, shutil, socket, subprocess, sys, tempfile, threading
from concurrent.futures import ThreadPoolExecutor

ours, gh, mark = map(os.path.abspath, sys.argv[1:4]); r = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1); count = int(sys.argv[5]) if len(sys.argv) > 5 else 1000
A = "https://api.github.com"
PLACES = [A] * 40 + ["https://evil.example"] * 14 + ["https://codeload.github.com", "https://api.github.com.evil.example", "https://api.github.computer.example", "https://api.github.com:443", "https://api.github.com:8443", "https://API.github.com", "https://api.github.com.", "https://user@api.github.com", "https://api.github.com@evil.example", "https://api.github.com%2eevil.example", "https://xapi.github.com", "http://api.github.com", "HTTPS://api.github.com", "//api.github.com", ""]
ENDS = ["", "?a=1,2", "?q=x%20y", "?u=https://api.github.com/", "/a//b"]
FIXED = {0: ([], [A + ".evil.example/s"]), 1: ([], [A + ":8443/v"]), 2: (["https://evil.example/x", A + "/m"], []), 3: ([A + "/1", "https://evil.example/x", A + "/m", A + "/n"], []), 4: (["https://evil.example/x"], [A + "/secret"]), 5: ([], [A + "/p?ids=1,2"]), 6: (["https://API.github.com/h"], [])}
plan = {}
for i in range(count):
    hops = [r.choice(PLACES) + "/h" + r.choice(ENDS) for _ in range(r.choice([0, 0, 1, 2, 3, 4]))]
    pages = [r.choice(PLACES) + "/p" + r.choice(ENDS) for _ in range(r.choice([0, 1, 1, 2, 3]))]
    plan[i] = FIXED.get(i, (hops, pages))
d = tempfile.mkdtemp(prefix="gh-urls-"); shutil.copy(mark, d + "/mark")
seen, state, lock = {}, {}, threading.Lock()


def serve(c, who, i):
    try:
        b = b""
        while b"\r\n\r\n" not in b:
            x = c.recv(65536)
            if not x: return
            b += x
        head = b.split(b"\r\n\r\n")[0].decode(); target = head.split(" ")[1]; host = re.search(r"(?im)^host: *(.*?)\r?$", head)[1]
        hops, pages = plan[i]
        with lock:
            n = state[who]; seen[who].append((host, target, "gho_madeup" in head))
            if n[0] < len(hops): to = hops[n[0]]; n[0] += 1; out = "HTTP/1.1 %d X\r\nLocation: %s\r\nContent-Length: 0\r\n\r\n" % ([301, 302, 303, 307, 308][(i + n[0]) % 5], to)
            else:
                body = json.dumps([{"page": n[1], "i": i}]); link = ""
                if n[1] < len(pages): link = 'Link: <https://api.github.com/z>; rel="last",%s<%s>; rel="next"\r\n' % (" " * (i % 2), pages[n[1]])
                n[1] += 1; out = "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n%sContent-Length: %d\r\n\r\n%s" % (link, len(body), body)
        c.sendall(out.encode())
    except OSError: pass
    finally: c.close()


def run(who, prog, i, args):
    w = "%s/%s" % (d, who); os.makedirs(w); seen[who], state[who] = [], [0, 0]
    s = socket.socket(socket.AF_UNIX); s.bind(w + "/s"); s.listen(64)
    def loop():
        while True:
            try: c, _ = s.accept()
            except OSError: return
            serve(c, who, i)
    threading.Thread(target=loop, daemon=True).start()
    open(w + "/config.yml", "w").write("version: 1\nhttp_unix_socket: %s/s\n" % w); open(w + "/hosts.yml", "w").write("github.com:\n    oauth_token: gho_madeup\n    user: ada\n")
    p = subprocess.run([prog] + args, env={"HOME": d, "GH_CONFIG_DIR": w, "BLOOD_GH_ORIGINAL": d + "/mark", "PATH": "/usr/bin:/bin"}, capture_output=True, stdin=subprocess.DEVNULL, timeout=30)
    # Wakes the thread that waits for the next connection, however long it took to get here.
    s.shutdown(socket.SHUT_RDWR); s.close(); return p.returncode, p.stdout, p.stderr


def one(i):
    args = ["api", "x"] + (["--paginate"] if plan[i][1] else []) + r2(i)
    a = run("a%d" % i, ours, i, args); b = run("b%d" % i, gh, i, args); mine, theirs = seen["a%d" % i], seen["b%d" % i]; bad = []; left = False
    for host, target, token in mine:
        if host != "api.github.com": left = True
        if token and (host != "api.github.com" or left): bad.append("token sent to %s%s%s" % (host, target, " after leaving" if left else ""))
    handed = a[0] == 77
    if not handed and a != b: bad.append("output %r, gh %r" % (a, b))
    # gh attaches the token again on the first redirect after the one that came back. That is the one place we differ on purpose.
    if not handed and [x[:2] for x in mine] != [x[:2] for x in theirs]: bad.append("asked %r, gh %r" % (mine, theirs))
    if not handed and any(x[2] and not y[2] for x, y in zip(mine, theirs)): bad.append("token where gh has none")
    return i, handed, bad, not handed and [x[2] for x in mine] != [x[2] for x in theirs]


def r2(i): return [[], ["--jq", ".[].page"], ["--slurp"] if plan[i][1] else []][i % 3]


with ThreadPoolExecutor(12) as ex: got = list(ex.map(one, range(count)))
wrong = [g for g in got if g[2]]
for g in wrong[:8]: print("WRONG", plan[g[0]], *g[2], sep="\n   ")
print("%d chains: %d wrong, %d answered here, %d handed over, %d where gh sends the token again and we don't" % (count, len(wrong), sum(not g[1] for g in got), sum(g[1] for g in got), sum(bool(g[3]) for g in got)))
shutil.rmtree(d, ignore_errors=True); sys.stdout.flush(); os._exit(bool(wrong))

"""The token in a desktop's keyring: `python3 keyring.py OURS GH MARK [seed]`.

A made-up session bus with a made-up keyring behind it, which can be locked, slow, broken or hostile. gh talks to
the same one. Real keyrings can't be told to misbehave, and one that is installed would answer in other tests too.
"""
import os, random, shutil, signal, socket, struct, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); ours, gh, mark = map(os.path.abspath, sys.argv[1:4]); seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
d = tempfile.mkdtemp(prefix="gh-kr-"); shutil.copy(mark, d + "/mark"); bad = 0; number = iter(range(10**6)); H = "/org/freedesktop/secrets"; LOGIN = H + "/collection/login"; ALIAS = H + "/aliases/default"
READS = {"Hello", "Get", "SearchItems", "OpenSession", "GetSecret"}


def end(l):
    # Without this the thread that waits for the next connection keeps the socket.
    l.shutdown(socket.SHUT_RDWR); l.close()


class Out:
    def __init__(s): s.b = bytearray()
    def fill(s, n): s.b += bytes(-len(s.b) % n); return s
    def u(s, n): s.fill(4); s.b += struct.pack("<I", n); return s
    def text(s, t): t = t.encode() if isinstance(t, str) else t; s.u(len(t)); s.b += t + b"\0"; return s
    def g(s, t): s.b += bytes([len(t)]) + t.encode() + b"\0"; return s
    def bytes(s, t): s.u(len(t)); s.b += t; return s
    def paths(s, ps):
        s.u(0); at = len(s.b)
        for p in ps: s.text(p)
        s.b[at - 4:at] = struct.pack("<I", len(s.b) - at); return s


def message(kind, serial, to, shape, body, flip=False):
    f = Out(); f.fill(8); f.b += b"\5"; f.g("u").u(to); f.fill(8); f.b += b"\7"; f.g("s").text("org.freedesktop.DBus")
    if shape: f.fill(8); f.b += b"\x08"; f.g("g").g(shape)
    if kind == 3: f.fill(8); f.b += b"\4"; f.g("s").text("org.freedesktop.DBus.Error.Failed")
    m = Out(); m.b += b"l" + bytes([kind, 1, 1]); m.u(len(body)).u(serial).u(len(f.b)); m.b += f.b; m.fill(8); return bytes(m.b) + bytes(body)


class Bus:
    """One keyring's behaviour: `how` holds what differs from a healthy one."""
    def __init__(s, **how):
        s.how = how; s.seen = []; s.flags = []; s.dir = "%s/b%d" % (d, next(number)); os.makedirs(s.dir); s.path = s.dir + "/bus"
        s.l = socket.socket(socket.AF_UNIX); s.l.bind(s.path); s.l.listen(64); threading.Thread(target=s.loop, daemon=True).start()
    def loop(s):
        while True:
            try: c, _ = s.l.accept()
            except OSError: return
            threading.Thread(target=s.guard, args=(c,), daemon=True).start()
    def guard(s, c):
        try: s.serve(c)
        except (OSError, struct.error, IndexError, ValueError): pass
        finally: c.close()
    def serve(s, c):
        r = c.makefile("rb"); how = s.how
        if how.get("mute"): return time.sleep(12)
        assert r.read(1) == b"\0"
        while True:
            l = r.readline()
            if not l: return
            w = l.split()
            if w == [b"AUTH"]: c.sendall(b"REJECTED EXTERNAL\r\n")
            elif w[0] == b"AUTH":
                if how.get("auth"): c.sendall(how["auth"]); continue
                assert bytes.fromhex(w[2].decode()) == str(os.getuid()).encode() if len(w) > 2 else True; c.sendall(b"OK 0123456789abcdef0123456789abcdef\r\n")
            elif w[0] == b"DATA": c.sendall(b"OK 0123456789abcdef0123456789abcdef\r\n")
            elif w[0] == b"BEGIN": break
            else: c.sendall(b"ERROR\r\n")
        n = 100
        while True:
            h = r.read(16)
            if len(h) < 16: return
            body, serial, fields = struct.unpack("<4xIII", h); f = r.read((fields + 7) // 8 * 8); b = r.read(body); at = 0; g = {}
            while at < fields:
                at = (at + 7) // 8 * 8; code = f[at]; kind = f[at + 2:at + 3]; at += 4
                if kind in b"so": at = (at + 3) // 4 * 4; k = struct.unpack_from("<I", f, at)[0]; g[code] = f[at + 4:at + 4 + k].decode(); at += 5 + k
                elif kind == b"g": g[code] = f[at + 1:at + 1 + f[at]].decode(); at += 2 + f[at]
                else: at = (at + 3) // 4 * 4 + 4
            s.seen.append(g[3]); s.flags.append(h[2]); n += 1; name = g[3]; path = g.get(1, "")
            if name == "Get": name = "Locked" if b"Locked" in b else "Collections"
            what = name + (" item" if name == "Locked" and "/item" not in path and False else " of item" if name == "Locked" and path.startswith("/i/") else "")
            if what in how.get("slow", {}): time.sleep(how["slow"][what])
            if how.get("cut") == what: c.sendall(message(2, n, serial, "s", Out().text("x").b)[:-7]); return
            if how.get("error") == what: c.sendall(message(3, n, serial, "s", Out().text("no").b)); continue
            kind, shape, o = 2, "", Out()
            if name == "Hello": shape = "s"; o.text(":1.7")
            elif name == "Collections": shape = "v"; o.g("ao").paths(how.get("collections", [LOGIN, H + "/collection/session"]))
            elif name == "Locked": shape = "v"; o.g("b").u(1 if how.get("locked") == ("item" if path.startswith("/i/") else "collection") else 0)
            elif name == "Unlock": shape = "aoo"; o.paths([p for p in (LOGIN, ALIAS, "/i/1", "/i/2") if p.encode() in b] if not how.get("locked") else []).text("/")
            elif name == "SearchItems":
                shape = "ao"; asked = [x for x in (b"ada", b"gh:github.com") if x in b]; o.paths(how.get("items", ["/i/1"]) if len(asked) == 2 and path == how.get("at", LOGIN) else [])
            elif name == "OpenSession": shape = "vo"; (o.g("ay").bytes(b"") if how.get("kde") else o.g("s").text("")).text("/s/1")
            elif name == "GetSecret": shape = "(oayays)"; o.text("/s/1").bytes(b"").bytes(how.get("secret", {}).get(path, how.get("token", b"gho_madeup"))).text("text/plain")
            reply = message(kind, n, serial, shape, o.b)
            if what == how.get("bend"): reply = how["with"](reply)
            if how.get("noise"): reply = message(4, 1, 0, "s", Out().text("noise").b) + message(2, 2, serial + 77, "s", Out().text("other").b) + reply
            if how.get("pieces"):
                for i in range(0, len(reply), 3): c.sendall(reply[i:i + 3]); time.sleep(.0002)
            else: c.sendall(reply)
    def close(s): end(s.l)


class Hub:
    """A GitHub that notes the token of each request, and can keep a call waiting."""
    def __init__(s, status=200, wait=0):
        s.status, s.wait, s.got = status, wait, []; s.path = "%s/h%d" % (d, next(number)); s.l = socket.socket(socket.AF_UNIX); s.l.bind(s.path); s.l.listen(64); threading.Thread(target=s.loop, daemon=True).start()
    def loop(s):
        while True:
            try: c, _ = s.l.accept()
            except OSError: return
            threading.Thread(target=s.serve, args=(c,), daemon=True).start()
    def serve(s, c):
        try:
            b = b""
            while b"\r\n\r\n" not in b:
                x = c.recv(65536)
                if not x: return
                b += x
            s.got.append(next((l.split(b": ", 1)[1].decode() for l in b.split(b"\r\n") if l.lower().startswith(b"authorization")), "")); time.sleep(s.wait)
            body = b'{"n":7}' if s.status == 200 else b'{"message":"Bad credentials"}'; c.sendall(b"HTTP/1.1 %d X\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n%s" % (s.status, len(body), body))
        except OSError: pass
        finally: c.close()


PLAIN = "github.com:\n    git_protocol: https\n    users:\n        ada:\n    user: ada\n"


def start(prog, bus, hub, words=("api", "x"), hosts=PLAIN, **more):
    w = "%s/r%d" % (d, next(number)); os.makedirs(w); open(w + "/config.yml", "w").write("version: 1\nhttp_unix_socket: %s\n" % hub.path); open(w + "/hosts.yml", "w").write(hosts); how = more.pop("popen", {})
    env = dict({"HOME": d, "GH_CONFIG_DIR": w, "XDG_CACHE_HOME": d + "/k", "PATH": "/usr/bin:/bin", "BLOOD_GH_ORIGINAL": d + "/mark", "GH_NO_UPDATE_NOTIFIER": "1", "DO_NOT_TRACK": "true", "DBUS_SESSION_BUS_ADDRESS": "unix:path=%s" % (bus.path if bus else "/nonexistent")}, **more)
    return subprocess.Popen([prog, *words], env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **how)


def ask(prog, bus, hub, *a, **k):
    t = time.time(); p = start(prog, bus, hub, *a, **k); o, e = p.communicate(timeout=60); return p.returncode, o, e, time.time() - t


def is_(what, ok, *seen):
    global bad; bad += not ok; print("%-66s %s" % (what, "ok" if ok else "WRONG " + " ".join(repr(s)[:400] for s in seen)))


def case(what, answered, both=True, **how):
    """`answered`: the token that bh is to send, or None when the call is gh's."""
    bus, hub, bus2, hub2 = Bus(**how), Hub(), Bus(**how), Hub(); a = ask(ours, bus, hub); bus.close(); ok = set(bus.seen) <= READS and all(f == 2 for f in bus.flags)
    if answered: ok &= a[:3] == (0, b'{"n":7}', b"") and hub.got == ["token " + answered]
    else: ok &= a[0] == 77 and not hub.got and a[3] < 1.5
    b = None
    if both: b = ask(gh, bus2, hub2); ok &= not answered or b[:3] == a[:3] and hub2.got == hub.got
    is_(what, ok, a, bus.seen, hub.got, b, hub2.got)


ask(ours, None, Hub()); T = "gho_madeup"
case("a healthy keyring", T); case("no collection named login: the default one", T, collections=[H + "/collection/kdewallet"], at=ALIAS); case("no collections in the list", T, collections=[], at=ALIAS)
case("KDE's way to open a session", T, kde=True, collections=[H + "/collection/kdewallet"], at=ALIAS); case("two entries: the first, as gh", "gho_one", items=["/i/2", "/i/1"], secret={"/i/2": b"gho_one", "/i/1": b"gho_two"}); case("a token of another kind", "github_pat_11A_b", token=b"github_pat_11A_b"); case("other messages in between", T, noise=True); case("a reply in small pieces", T, pieces=True)
case("a locked keyring", None, locked="collection", both=False); case("a locked entry", None, locked="item", both=False); case("no entry", None, items=[]); case("an empty token", None, token=b"", both=False); case("a line break in the token", None, token=b"gho_a\r\nX: y", both=False); case("a token that isn't ASCII", None, token="gho_é".encode(), both=False); case("a huge token", None, token=b"g" * 300000, both=False)
for w in ("Hello", "Collections", "Locked", "SearchItems", "Locked of item", "OpenSession", "GetSecret"):
    case("an error from " + w, None, error=w, both=False); case("cut off in the middle of " + w, None, cut=w, both=False); case("no answer to " + w, None, slow={w: 3}, both=False)
case("slow, but in time", T, slow={"SearchItems": .03}); case("slow in every step", None, slow=dict.fromkeys(["Hello", "Collections", "Locked", "SearchItems", "Locked of item", "OpenSession", "GetSecret"], .06), both=False)
case("a bus that says nothing", None, mute=True, both=False); case("a bus that lets nobody in", None, auth=b"REJECTED EXTERNAL\r\n", both=False); case("a bus that talks without end", None, auth=b"x" * 5000, both=False)

# A bus whose waiting line is full, as when it has stopped.
w = d + "/full"; l = socket.socket(socket.AF_UNIX); l.bind(w); l.listen(0); held = []
for _ in range(8):
    x = socket.socket(socket.AF_UNIX); x.setblocking(False); held.append(x)
    try: x.connect(w)
    except OSError: break
hub = Hub(); a = ask(ours, None, hub, DBUS_SESSION_BUS_ADDRESS="unix:path=" + w); is_("a bus that takes no more connections", a[0] == 77 and a[3] < 1.5, a)

r = random.Random(seed)
def bent(i):
    q = random.Random("%d %d" % (seed, i)); at = q.choice(["Hello", "Collections", "Locked", "SearchItems", "OpenSession", "GetSecret", "GetSecret"])
    def bend(m):
        m = bytearray(m)
        for _ in range(q.choice([1, 1, 2, 4])):
            k = q.randrange(len(m)); how = q.randrange(4)
            if how == 0: m[k] = q.randrange(256)
            elif how == 1: m[k & ~3:(k & ~3) + 4] = struct.pack("<I", q.choice([0, 1, 7, 0xFFFFFFFF, 0x7FFFFFFF, 0x80000000, len(m), len(m) + 1]))
            elif how == 2: del m[k:k + q.randrange(1, 9)]
            else: m[k:k] = bytes(q.randrange(256) for _ in range(q.randrange(1, 9)))
        return bytes(m)
    bus, hub = Bus(bend=at, **{"with": bend}), Hub(); a = ask(ours, bus, hub); bus.close(); end(hub.l); sent = [g[6:] for g in hub.got]
    # A changed letter inside the token is a token to anybody. What isn't the token's own text must never be sent.
    fine = a[0] == 77 and not sent or a[0] == 0 and len(sent) == 1 and (at == "GetSecret" and sent[0].isascii() and " " not in sent[0] or sent[0] == T)
    return fine and a[3] < 2 and set(bus.seen) <= READS, a[0] == 0, (i, at, a, sent)
with ThreadPoolExecutor(12) as ex: got = list(ex.map(bent, range(600)))
is_("600 damaged replies: %d left to gh, none misread" % sum(not g[1] for g in got), all(g[0] for g in got), [g[2] for g in got if not g[0]][:3])

def quiet(what, words=("api", "x"), hosts=PLAIN, code=0, **env):
    bus, hub = Bus(), Hub(); a = ask(ours, bus, hub, words, hosts, **env); is_(what, not bus.seen and a[0] == code, a, bus.seen)
quiet("a token in hosts.yml: the keyring isn't asked", hosts=PLAIN + "    oauth_token: gho_infile\n"); quiet("a token in the environment: the keyring isn't asked", GH_TOKEN="gho_env")
for w in (["pr", "create"], ["api", "x", "-X", "POST"], ["api", "x", "-f", "a=b"], ["pr", "view", "1", "-R", "o/r"], ["pr", "view", "1", "-R", "o/r", "--json", "nofield"], ["api", "graphql", "-f", "query=mutation{x}"], ["issue", "list", "-R", "o/r", "--nonsense"]): quiet("left to gh without asking the keyring: " + " ".join(w), w, code=77)
quiet("no user in hosts.yml", hosts="github.com:\n    git_protocol: https\n", code=77)
for address in ("unix:abstract=/x", "tcp:host=localhost", "unix:path=relative", "unix:path=/x;unix:path=/y", "unix:path=/a%20b", "unix:tmpdir=/tmp"): quiet("left to gh: " + address, code=77, DBUS_SESSION_BUS_ADDRESS=address)

bus, h1, h2 = Bus(token=b"gho_verysecret"), Hub(401), Hub(401); a, b = ask(ours, bus, h1), ask(gh, bus, h2); is_("a refused token: gh's words, and the token isn't among them", a[:3] == b[:3] and a[0] == 1 and b"verysecret" not in a[1] + a[2], a, b)
bus, h1, h2 = Bus(token=b"ghp_verysecret"), Hub(401), Hub(401); a, b = ask(ours, bus, h1), ask(gh, bus, h2); is_("the same for one that wasn't from a login", a[:3] == b[:3] and a[0] == 1, a, b)

# While the token is in memory: no core file, and closed to the user's other programs.
import resource
def state(hosts):
    bus, hub = Bus(), Hub(wait=4); w = "%s/c%d" % (d, next(number)); os.makedirs(w); p = start(ours, bus, hub, hosts=hosts, popen={"cwd": w, "preexec_fn": lambda: resource.setrlimit(resource.RLIMIT_CORE, (resource.RLIM_INFINITY,) * 2)})
    while not hub.got: time.sleep(.01)
    try: open("/proc/%d/mem" % p.pid, "rb").close(); closed = False
    except PermissionError: closed = True
    p.send_signal(signal.SIGSEGV); _, st = os.waitpid(p.pid, 0); p.returncode = 1; return closed, os.WCOREDUMP(st)
hard = resource.getrlimit(resource.RLIMIT_CORE)[1]; a, b = state(PLAIN), state(PLAIN + "    oauth_token: gho_infile\n")
is_("a crash leaves no core file" + ("" if b[1] else " (this machine never does)"), not a[1] and (a[0] or os.getuid() == 0), a, b); is_("without a token from the keyring it would", b[1] or hard == 0, b)
is_("nothing of the token on the disk", subprocess.run(["grep", "-rlE", "gho_madeup|verysecret", d, "--exclude=mark"], capture_output=True).stdout == b"")
shutil.rmtree(d, ignore_errors=True); sys.exit(bad > 0)

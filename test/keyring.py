"""The token in a desktop's keyring: `python3 keyring.py OURS GH MARK [seed]`.

A made-up session bus with a made-up keyring behind it, which can be locked, slow, broken or hostile. gh talks to
the same one. Real keyrings can't be told to misbehave, and one that is installed would answer in other tests too.
"""
import os, random, shutil, signal, socket, struct, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); ours, gh, mark = map(os.path.abspath, sys.argv[1:4]); seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
d = tempfile.mkdtemp(prefix="gh-kr-"); shutil.copy(mark, d + "/mark"); bad = 0; number = iter(range(10**6)); H = "/org/freedesktop/secrets"; LOGIN = H + "/collection/login"; ALIAS = H + "/aliases/default"
READS = {"Hello", "GetNameOwner", "Get", "SearchItems", "OpenSession", "GetSecret"}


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


def message(kind, serial, to, shape, body, sender=":1.5"):
    f = Out(); f.fill(8); f.b += b"\5"; f.g("u").u(to); f.fill(8); f.b += b"\7"; f.g("s").text(sender)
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
            kind = 2
            def made(how):
                shape, o = "", Out()
                if name == "Hello": shape = "s"; o.text(":1.7")
                elif name == "GetNameOwner": shape = "s"; o.text(how.get("owner", ":1.5")); assert b"org.freedesktop.secrets" in b
                elif name == "Collections": shape = "v"; o.g("ao").paths(how.get("collections", [LOGIN, H + "/collection/session"]))
                elif name == "Locked": shape = "v"; o.g("b").u(1 if how.get("locked") == ("item" if path.startswith("/i/") else "collection") else 0)
                elif name == "Unlock": shape = "aoo"; o.paths([p for p in (LOGIN, ALIAS, "/i/1", "/i/2") if p.encode() in b] if not how.get("locked") else []).text("/")
                elif name == "SearchItems":
                    shape = "ao"; asked = [x for x in (b"ada", b"gh:github.com") if x in b]; o.paths(how.get("items", ["/i/1"]) if len(asked) == 2 and path == how.get("at", LOGIN) else [])
                elif name == "OpenSession": shape = "vo"; (o.g("ay").bytes(b"") if how.get("kde") else o.g("s").text("")).text("/s/1")
                elif name == "GetSecret": shape = "(oayays)"; o.text(how.get("session", "/s/1")).bytes(b"").bytes(how.get("secret", {}).get(path, how.get("token", b"gho_madeup"))).text("text/plain")
                return shape, o
            shape, o = made(how)
            who = "org.freedesktop.DBus" if name in ("Hello", "GetNameOwner") else ":1.5"; reply = message(kind, n, serial, shape, o.b, who)
            if what in how.get("forged", ()):
                # Another program answers first: that it is the keyring, that nothing is locked, with a secret of its own.
                f, g_ = made({"owner": ":1.66", "items": ["/i/2"], "token": b"gho_forged"}); reply = message(2, 3, serial, f, g_.b, ":1.66") + reply
            if what == how.get("bend"): reply = how["with"](reply)
            if how.get("noise"): reply = message(4, 1, 0, "s", Out().text("noise").b) + message(2, 2, serial + 77, "s", Out().text("other").b) + reply
            if how.get("pieces"):
                for i in range(0, len(reply), 3): c.sendall(reply[i:i + 3]); time.sleep(.0002)
            else: c.sendall(reply)
    def close(s): end(s.l)


class Hub:
    """A GitHub that notes the token of each request, and can keep a call waiting."""
    def __init__(s, status=200, wait=0, body=None):
        s.status, s.wait, s.got, s.body = status, wait, [], body; s.path = "%s/h%d" % (d, next(number)); s.l = socket.socket(socket.AF_UNIX); s.l.bind(s.path); s.l.listen(64); threading.Thread(target=s.loop, daemon=True).start()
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
            body = b'{"n":7}' if s.status == 200 else b'{"message":"Bad credentials"}'; body = s.body or body; c.sendall(b"HTTP/1.1 %d X\r\nContent-Type: application/json\r\nContent-Length: %d\r\n\r\n%s" % (s.status, len(body), body))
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
    bus, hub, bus2, hub2 = Bus(**how), Hub(), Bus(**how), Hub(); a = ask(ours, bus, hub); bus.close()
    # On a busy machine the pieces alone can take longer than bh waits. Then that is what the call showed.
    for _ in range(5 if how.get("pieces") else 0):
        if a[0] == 77 and a[3] > .12: bus, hub = Bus(**how), Hub(); a = ask(ours, bus, hub); bus.close()
    ok = set(bus.seen) <= READS and all(f == 2 for f in bus.flags)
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
case("a secret for another session", None, session="/s/2", both=False); case("another program answers first: the secret", T, forged=["GetSecret"], both=False); case("another program answers first: the entry", T, forged=["SearchItems"], secret={"/i/2": b"gho_forged"}, both=False); case("another program says it is the keyring, and answers all", T, forged=["GetNameOwner", "Collections", "Locked", "Locked of item", "SearchItems", "OpenSession", "GetSecret"], secret={"/i/1": T.encode(), "/i/2": b"gho_forged"}, both=False); case("another program says that a locked keyring is open", None, forged=["Locked"], locked="collection", both=False)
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

for words in (["pr", "view", "1", "-R", "o/r", "--json", "title"], ["pr", "list", "-R", "o/r"], ["pr", "checks", "1", "-R", "o/r"], ["pr", "diff", "1", "-R", "o/r"], ["issue", "view", "1", "-R", "o/r", "--comments"], ["run", "list", "-R", "o/r", "--json", "name"], ["run", "view", "1", "-R", "o/r", "--log"], ["search", "prs", "x"], ["release", "list", "-R", "o/r"], ["release", "view", "-R", "o/r"], ["api", "graphql", "-f", "query={a}"]):
    texts = []
    for status, body in ((401, b"<html>who are you</html>"), (401, None), (403, b'{"message":"no","errors":["x"]}'), (200, b"<html>sign in</html>"), (200, b'{"errors":[{"message":"no"}]}'), (502, b"")):
        bus, hub = Bus(token=b"gho_verysecret"), Hub(status, body=body); a = ask(ours, bus, hub, words); texts.append((a[:3], hub.got))
    is_("in no error of: " + " ".join(words[:2]), all(b"verysecret" not in a[1] + a[2] for a, _ in texts) and all(g and set(g) == {"token gho_verysecret"} for _, g in texts), texts)
if "2.108" in gh:
    bus, hub = Bus(), Hub(); a = ask(ours, bus, hub, ("api", "repos/o/r/pulls/1"), CLAUDECODE="1"); notes = [f for f in os.listdir(d + "/k/blood-gh") if f.startswith("events-")]; is_("the daily note is there, without the token", len(notes) == 1 and "gho" not in notes[0] and b"gho" not in open(d + "/k/blood-gh/" + notes[0], "rb").read() and len(hub.got) == 2, a, notes, hub.got)

# Variables that aren't UTF-8 are not the same as none.
def raw(what, name, value, bus=None, code=77): b, hub = bus or Bus(), Hub(); a = ask(ours, b, hub, **{name: value}); is_("not UTF-8: " + what, a[0] == code and not hub.got, a, b.seen, hub.got)
raw("the token", "GH_TOKEN", b"gho_\xff"); raw("the older name for it", "GITHUB_TOKEN", b"gho_\xff"); raw("the bus", "DBUS_SESSION_BUS_ADDRESS", b"unix:path=/tmp/\xff"); raw("the host", "GH_HOST", b"x\xff"); raw("an agent", "CLAUDECODE", b"\xff"); raw("the settings' folder", "GH_CONFIG_DIR", b"/tmp/\xff"); raw("which gh is the original: none is taken", "BLOOD_GH_ORIGINAL", b"/\xff", code=127); odd = d.encode() + b"/m\xffrk"; shutil.copy(d + "/mark", odd); raw("the original gh's name: that one runs", "BLOOD_GH_ORIGINAL", odd)
# A bus at exactly the path that is written there, which isn't the one that is meant.
for odd in ("b%20c", "a b", "x;y", "z*"):
    bus = Bus(); os.link(bus.path, bus.dir + "/" + odd); hub = Hub(); a = ask(ours, None, hub, DBUS_SESSION_BUS_ADDRESS="unix:path=%s/%s" % (bus.dir, odd)); is_("left to gh: a path with " + odd, a[0] == 77 and not bus.seen, a, bus.seen)

# Started with rights that aren't the caller's own: then the keyring isn't touched.
mine = [g for g in os.getgroups() if g != os.getgid()]
if mine:
    lent = d + "/lent"; shutil.copy(ours, lent); os.chown(lent, -1, mine[0]); os.chmod(lent, 0o2755); bus, hub = Bus(), Hub(); a = ask(lent, bus, hub); is_("with another group's rights: left to gh", a[0] == 77 and not bus.seen and not hub.got, a, bus.seen)
else: print("with another group's rights: not tried, this user has one group only")

# While the token is in memory: no core file, and closed to the user's other programs.
import resource
def state(hosts):
    bus, hub = Bus(), Hub(wait=4); w = "%s/c%d" % (d, next(number)); os.makedirs(w); p = start(ours, bus, hub, hosts=hosts, popen={"cwd": w, "preexec_fn": lambda: resource.setrlimit(resource.RLIMIT_CORE, (resource.RLIM_INFINITY,) * 2)})
    for _ in range(1500):
        if hub.got: break
        time.sleep(.01)
    else: p.kill(); p.communicate(); return "never asked", "never asked"
    try: open("/proc/%d/mem" % p.pid, "rb").close(); closed = False
    except PermissionError: closed = True
    p.send_signal(signal.SIGSEGV); _, st = os.waitpid(p.pid, 0); p.returncode = 1; return closed, os.WCOREDUMP(st)
hard = resource.getrlimit(resource.RLIMIT_CORE)[1]; a, b = state(PLAIN), state(PLAIN + "    oauth_token: gho_infile\n")
is_("a crash leaves no core file" + ("" if b[1] else " (this machine never does)"), not a[1] and (a[0] or os.getuid() == 0), a, b); is_("without a token from the keyring it would", b[1] or hard == 0, b)
is_("nothing of the token on the disk", subprocess.run(["grep", "-rlE", "gho_madeup|verysecret", d, "--exclude=mark"], capture_output=True).stdout == b"")
shutil.rmtree(d, ignore_errors=True); sys.exit(bad > 0)

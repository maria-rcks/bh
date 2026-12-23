"""Logs that nobody writes by accident: `python3 zips.py OURS GH MARK CC [seed]`.

Hostile and damaged zip files, from GitHub and lying in the cache, each beside gh; very large ones under a ceiling
of 128 MB; and what a call leaves on the disk, also on a disk that can't make files without a name.
"""
import io, json, os, random, resource, shutil, signal, socket, stat, struct, subprocess, sys, tempfile, threading, time, zipfile, zlib
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); ours, gh, mark = map(os.path.abspath, sys.argv[1:4]); cc = sys.argv[4]; r = random.Random(int(sys.argv[5]) if len(sys.argv) > 5 else 1)
d = tempfile.mkdtemp(prefix="gh-zips-"); shutil.copy(mark, d + "/mark"); bad = 0; count = iter(range(10**6)); MB = 1 << 20; T = "2026-01-02T03:04:05Z"; NAME = "run-log-%d-1767323045.zip"; leaks = []; stage = {}; lock = threading.Lock()


def is_(what, ok, *seen):
    global bad; bad += not ok; print("%-74s %s" % (what, "ok" if ok else "WRONG " + " ".join(repr(s)[:300] for s in seen)))


def step(n, name=None, end="success"): return {"name": name or "step %d" % n, "status": "completed", "conclusion": end, "number": n, "started_at": T, "completed_at": T}
def job(run, i=0, name="build", steps=(), end="success"): return {"id": run * 1000 + i, "run_id": run, "status": "completed", "conclusion": end, "name": name, "steps": list(steps), "started_at": T, "completed_at": T, "html_url": "https://github.com/o/r", "labels": ["ubuntu-latest"]}
def zipped(files, how=zipfile.ZIP_DEFLATED, comment=b""):
    o = io.BytesIO()
    with zipfile.ZipFile(o, "w", how) as z:
        for n, b in files: z.writestr(n, b)
        z.comment = comment
    return o.getvalue()


class Net:
    """GitHub for made-up runs, and the place where it keeps logs. Counts what each caller asks."""
    def __init__(s): s.l = socket.socket(socket.AF_UNIX); s.path = d + "/s"; s.l.bind(s.path); s.l.listen(256); threading.Thread(target=s.loop, daemon=True).start()
    def loop(s):
        while True: c, _ = s.l.accept(); threading.Thread(target=s.serve, args=(c,), daemon=True).start()
    def serve(s, c):
        try:
            q = b""
            while b"\r\n\r\n" not in q:
                x = c.recv(65536)
                if not x: return
                q += x
            h = q.decode("latin-1"); path = h.split(" ")[1].split("?")[0]; host = [l for l in h.split("\r\n") if l.lower().startswith("host:")][0][5:].strip(); token = "\r\nauthorization:" in h.lower(); w = path.strip("/").split("/"); code, kind, body, more = 200, "application/json", b"{}", ""
            if host != "api.github.com" or w[0] == "back":
                if token: leaks.append(host + path)
            if w[0] in ("blob", "back"):
                x = stage[int(w[1])]; kind = "application/zip"; body = x["zip"] if w[2] == "run" else x["alone"].get(int(w[3]), b"")
                if w[2] != "run" and int(w[3]) not in x["alone"]: code = 404
                if w[0] == "blob" and x.get("back"): code, body, more = 302, b"", "Location: https://api.github.com/back/%s\r\n" % "/".join(w[1:])
            elif w[4] == "runs" and len(w) == 6: body = json.dumps({"id": int(w[5]), "name": "ci", "status": "completed", "conclusion": "failure", "workflow_id": 1, "created_at": T, "updated_at": T, "run_started_at": T, "head_branch": "main", "head_commit": {"id": "%040x" % 7, "message": "x"}, "jobs_url": "https://api.github.com/repos/o/r/actions/runs/%s/jobs" % w[5]}).encode()
            elif w[4] == "workflows": body = b'{"id":1,"name":"CI","created_at":"2020-01-10T23:10:37.000Z"}'
            elif w[-1] == "jobs": js = stage[int(w[5])]["jobs"]; body = json.dumps({"total_count": len(js), "jobs": js}).encode()
            elif w[-1] == "logs": n = int(w[5]); code, body, more = 302, b"", "Location: https://logs.blob.test/blob/%s\r\n" % ("%d/run" % n if w[4] == "runs" else "%d/job/%d" % (n // 1000, n))
            c.sendall(("HTTP/1.1 %d X\r\nContent-Type: %s\r\n%sContent-Length: %d\r\n\r\n" % (code, kind, more, len(body))).encode()); c.sendall(body)
        except (OSError, KeyError): pass
        finally: c.close()


net = Net(); conf = d + "/conf"; os.makedirs(conf); open(conf + "/config.yml", "w").write("version: 1\nhttp_unix_socket: %s\n" % net.path); open(conf + "/hosts.yml", "w").write("github.com:\n    oauth_token: gho_madeup\n    user: ada\n")
def put(jobs, zip=None, files=(), alone=None, **k):
    with lock: n = 7000 + next(count)
    js = jobs(n); stage[n] = dict(jobs=js, zip=zip if zip is not None else zipped(files), alone={js[i]["id"]: b for i, b in (alone or {}).items()}, **k); return n
def ask(prog, n, cache, *more, ceiling=0, umask=0o022, become=True, out=subprocess.PIPE):
    note = "%s/note%d" % (d, next(count)); env = {"HOME": d, "PATH": "/usr/bin:/bin", "GH_CONFIG_DIR": conf, "XDG_CACHE_HOME": cache, "BLOOD_GH_ORIGINAL": d + "/mark", "DO_NOT_TRACK": "true", "GH_NO_UPDATE_NOTIFIER": "1", "HANDED": note}
    if become: env["TARGET"] = gh
    def before(): os.umask(umask); ceiling and resource.setrlimit(resource.RLIMIT_AS, (ceiling, ceiling))
    p = subprocess.run([prog, "run", "view", str(n), "-R", "o/r"] + (list(more) or ["--log"]), env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.PIPE, timeout=100, preexec_fn=before); return (p.returncode, p.stdout, p.stderr.replace(cache.encode(), b"C")), os.path.exists(note)
def folder(): f = "%s/c%d" % (d, next(count)); os.makedirs(f); return f
ask(ours, put(lambda n: [job(n)], files=[("0_build.txt", b"x\n")]), folder())

# Zip files with something wrong. Whatever bh does with one, what comes out has to be gh's.
L = b"one\ntwo\n"; base = [("0_build.txt", L), ("build/1_a.txt", b"step one\n"), ("build/2_b.txt", b"step two\n" * 50)]; Z = zipped(base); STEPS = [step(1, "a"), step(2, "b", "failure")]
def end_of(z): return z.rindex(b"PK\5\6")
def patched(z, at, b): return z[:at] + b + z[at + len(b):]
def entry(z, k):
    at = struct.unpack("<I", z[end_of(z) + 16:end_of(z) + 20])[0]
    for _ in range(k): n, x, c = struct.unpack("<HHH", z[at + 28:at + 34]); at += 46 + n + x + c
    return at
def field(k, off, b, z=Z): return patched(z, entry(z, k) + off, b)
u16, u32 = lambda n: struct.pack("<H", n), lambda n: struct.pack("<I", n); E = end_of(Z); other = zipped([("0_build.txt", b"the other file\n")]); inner = zipped([("0_build.txt", b"inside the remark\n")])
def descriptor(mark, crc=None):
    body = zlib.compressobj(9, zlib.DEFLATED, -15); body = body.compress(L) + body.flush(); c = zlib.crc32(L); n = b"0_build.txt"; tail = (b"PK\7\x08" if mark else b"") + u32(c if crc is None else crc) + u32(len(body)) + u32(len(L)); h = b"PK\3\4" + u16(20) + u16(8) + u16(8) + b"\0" * 16 + u16(len(n)) + u16(0) + n + body + tail
    dirs = b"PK\1\2" + u16(20) + u16(20) + u16(8) + u16(8) + b"\0" * 4 + u32(c) + u32(len(body)) + u32(len(L)) + u16(len(n)) + b"\0" * 12 + u32(0) + n; return h + dirs + b"PK\5\6" + b"\0" * 4 + u16(1) * 2 + u32(len(dirs)) + u32(len(h)) + u16(0)
def same_bytes():
    """Many entries that all point to one and the same packed file."""
    one = zipped([("0_build.txt", b"\n" * MB)]); at = entry(one, 0); e = one[at:end_of(one)]; dirs = b"".join(e.replace(b"0_build.txt", b"%d_build.txt" % (i % 10)) for i in range(300)); return one[:at] + dirs + b"PK\5\6" + b"\0" * 4 + u16(300) * 2 + u32(len(dirs)) + u32(at) + u16(0)
ODD = [("as it should be", Z), ("nothing", b""), ("no zip", b"hello"), ("empty", zipped([])), ("cut in the middle", Z[:len(Z) // 2]), ("last byte missing", Z[:-1]), ("two in a row", Z + other), ("something ahead", b"#!/bin/sh\n" + Z), ("something behind", Z + b"junk"), ("a remark", zipped(base, comment=b"hello")), ("a remark that is a zip", zipped(base, comment=inner)), ("a remark with a mark", zipped(base, comment=b"PK\5\6 and more" + b"x" * 30)), ("a remark longer than the file", patched(Z, E + 20, u16(500))), ("a remark cut", zipped(base, comment=b"y" * 60)[:-9]),
       ("a wrong count", patched(Z, E + 10, u16(2))), ("both counts wrong", patched(Z, E + 8, u16(9) * 2)), ("the count for large ones", patched(Z, E + 8, u16(0xFFFF) * 2)), ("a list that is longer", patched(Z, E + 12, u32(9999999))), ("a list that is shorter", patched(Z, E + 12, u32(40))), ("a list elsewhere", patched(Z, E + 16, u32(3))), ("a list beyond the end", patched(Z, E + 16, u32(0xFFFFFFF0))), ("the list's place for large ones", patched(Z, E + 16, u32(0xFFFFFFFF))),
       ("a wrong checksum", field(0, 16, u32(1))), ("no checksum", field(0, 16, u32(0))), ("a checksum of a step", field(2, 16, u32(1))), ("a size too small", field(0, 24, u32(3))), ("a size too large", field(0, 24, u32(4 * MB))), ("packed: too short", field(0, 20, u32(4))), ("packed: into the next", field(0, 20, u32(60))), ("packed: beyond the end", field(0, 20, u32(0x7FFFFFFF))), ("size for large ones", field(0, 24, u32(0xFFFFFFFF))), ("another way to pack", field(0, 10, u16(12))), ("said to be plain", field(0, 10, u16(0))), ("locked", field(0, 8, u16(1))), ("file elsewhere", field(0, 42, u32(5))), ("file beyond the end", field(0, 42, u32(0xFFFFFF0))), ("steps swapped", patched(field(1, 42, Z[entry(Z, 2) + 42:entry(Z, 2) + 46]), entry(Z, 2) + 42, Z[entry(Z, 1) + 42:entry(Z, 1) + 46])),
       ("another name at the file itself", Z.replace(b"0_build.txt", b"9_other.txt", 1)), ("a name that isn't text", Z.replace(b"0_build.txt", b"0_bu\xffld.txt")), ("a name twice", zipped([("0_build.txt", b"first\n"), ("0_build.txt", b"second\n")])), ("a folder of that name", zipped([("build/", b""), ("0_build.txt/", b""), ("1_build.txt", L)])), ("a way out", zipped([("../0_build.txt", b"no\n"), ("0_build.txt", L)])), ("not packed", zipped(base, zipfile.ZIP_STORED)), ("not packed, a wrong checksum", (lambda z: patched(z, entry(z, 0) + 16, u32(7)))(zipped(base, zipfile.ZIP_STORED))), ("checksum behind the file", descriptor(True)), ("the same without a mark", descriptor(False)), ("a wrong one behind the file", descriptor(True, 7)), ("text that isn't text", zipped([("0_build.txt", b"good\nba\xffd\nmore\n")])), ("bad byte, 4095 after it", zipped([("0_build.txt", b"\xff" + b"z" * 4095)])), ("bad byte, 4096 after it", zipped([("0_build.txt", b"\xff" + b"z" * 4096)])), ("bad byte, 4095 after it, not packed", zipped([("0_build.txt", b"\xff" + b"z" * 4095)], zipfile.ZIP_STORED))]
for i in range(120):
    b = bytearray(Z)
    for _ in range(r.choice([1, 1, 2, 4])): b[r.randrange(E - 260 if i % 2 else 0, len(b))] = r.randrange(256)
    ODD.append(("damage %d" % i, bytes(b)))
def odd(k):
    what, z = ODD[k]; plain = k % 3 == 0 if "damage" in what else "step" not in what and what != "as it should be"; n = put(lambda n: [job(n, 0, "build", [] if plain else STEPS, "failure")], zip=z); wrong = []; here = 0
    for flag in ("--log", "--log-failed"):
        a, b = folder(), folder()
        for look in ("sent", "kept"):
            (x, handed), (y, _) = ask(ours, n, a, flag), ask(gh, n, b, flag); here += not handed
            if x != y: wrong.append((flag, look, x, y))
        if os.path.isdir(b + "/gh"): os.makedirs(a + "/gh", exist_ok=True); open("%s/gh/%s" % (a, NAME % n), "wb").write(z); (x, handed) = ask(ours, n, a, flag); y = ask(gh, n, b, flag)[0]; wrong += [(flag, "laid there", x, y)] * (x != y)
    return what, wrong, here
with ThreadPoolExecutor(8) as ex: got = list(ex.map(odd, range(len(ODD))))
for what, wrong, _ in got:
    if wrong or not what.startswith("damage"): is_("zip: " + what, not wrong, *wrong[:2])
is_("zip: 120 damaged ones, %d looks answered here" % sum(g[2] for g in got if g[0].startswith("damage")), not any(g[1] for g in got if g[0].startswith("damage")))

# Which steps, and how many jobs.
def beside(what, n, *flags, both=True):
    (x, handed), y = ask(ours, n, folder(), *flags), ask(gh, n, folder(), *flags)[0]; is_(what, x == y and not handed, x, y, handed); return x
mixed = [step(1, "good"), step(2, "bad", "failure"), step(3, "good too"), step(4, "late", "timed_out"), step(5, "left out", "skipped")]; files = [("build/%d_%s.txt" % (s["number"], s["name"]), b"line of %d\n" % s["number"]) for s in mixed]
x = beside("--log-failed: only the steps that failed", put(lambda n: [job(n, 0, "build", mixed, "failure"), job(n, 1, "fine", [step(1)])], files=files + [("fine/1_step 1.txt", b"no\n")]), "--log-failed"); is_("  and those are two", x[1] == b"build\tbad\tline of 2\nbuild\tlate\tline of 4\n", x)
beside("--log: all of them", put(lambda n: [job(n, 0, "build", mixed, "failure")], files=files)); many = lambda k: (lambda n: [job(n, i, "job %d" % i) for i in range(k)])
beside("25 jobs that aren't in the file", put(many(25), files=[], alone={i: b"alone %d\n" % i for i in range(25)})); x = beside("26 are too many", put(many(26), files=[], alone={i: b"alone\n" for i in range(26)})); is_("  and gh's words for it", b"too many API requests" in x[2], x)
beside("one of them is gone", put(many(4), files=[("0_job 0.txt", L)], alone={1: b"one\n", 3: b"three\n"}))
n = put(lambda n: [job(n), job(n, 1, "alone")], files=[("0_build.txt", L)], alone={1: b"by itself\n"}, back=True); ask(ours, n, folder()); is_("sent back to GitHub by the other host: without the token", not leaks, leaks)

# Where a piece of 64 KB ends, and the longest line that an older gh reads.
P = 65536
for how, kind in ((zipfile.ZIP_STORED, "plain"), (zipfile.ZIP_DEFLATED, "packed")):
    for what, text in (("a line end cut in two", b"a" * (2 * P - 1) + b"\r\nnext\n"), ("a character cut in two", b"a" * (2 * P - 1) + "\u009b".encode() + b"a" * P + b"\n"), ("a line of 64 KB", b"a" * P + b"\nnext\n"), ("one byte less", b"a" * (P - 1) + b"\nnext\n"), ("a last line of 64 KB", b"a" * P), ("one byte less, the last", b"a" * (P - 1))): beside("%s, %s" % (what, kind), put(lambda n: [job(n)], zip=zipped([("0_build.txt", text)], how)))
for k in (4094, 4095, 4096): beside("by itself, %d bytes after one that isn't text" % k, put(lambda n: [job(n)], files=[], alone={0: b"x" * 100 + b"\xff" + b"y" * k}))

# Large ones. The ceiling is on addresses, so it counts more than what is used.
def large(what, n, size):
    c = folder(); null = open("/dev/null", "wb"); q = subprocess.Popen(["wc", "-c"], stdin=subprocess.PIPE, stdout=subprocess.PIPE); ask_ = ask(ours, n, c, ceiling=128 * MB, become=False, out=q.stdin); q.stdin.close(); k = int(q.stdout.read()); is_("under 128 MB: " + what, ask_[0][0] == 0 and k == size, ask_, k, size)
feed = zipped([("0_build.txt", b"\n" * (64 * MB))]); large("64 MB of empty lines", put(lambda n: [job(n)], zip=feed), 64 * MB * (len("build\tUNKNOWN STEP\t") + 1)); line = b"2026-01-02T03:04:05.1234567Z an ordinary line of a log, about as long as they are\n"
large("100 jobs of one name", put(lambda n: [job(n, i) for i in range(100)], files=[("0_build.txt", line * 100000)]), 100 * 100000 * (len(line) + 19)); large("40 jobs of 8 MB", put(many(40), files=[("%d_job %d.txt" % (i, i), line * 100000) for i in range(40)]), sum(100000 * (len(line) + len("job %d\tUNKNOWN STEP\t" % i)) for i in range(40)))
large("200 jobs of 3 MB", put(many(200), files=[("%d_job %d.txt" % (i, i), line * 38000) for i in range(200)]), sum(38000 * (len(line) + len("job %d\tUNKNOWN STEP\t" % i)) for i in range(200))); large("one line of 200 MB", put(lambda n: [job(n)], files=[("0_build.txt", b"a" * (200 * MB))]), 200 * MB + 20 if "2.108" in gh else 0); large("300 names for one file", put(lambda n: [job(n)], zip=same_bytes()), MB * 20)

x = ask(ours, put(many(2), files=[], alone={0: line * 170000, 1: b"x\n"}), folder(), ceiling=20 * MB, become=False); is_("no memory left: a sentence, and nothing else", x == ((1, b"", b"gh: out of memory\n"), False), x)
# What lies in the cache in the file's place.
n = put(lambda n: [job(n)], files=[("0_build.txt", L)])
def lying(what, make):
    out = []
    for prog in (ours, gh):
        c = folder(); os.makedirs(c + "/gh"); make("%s/gh/%s" % (c, NAME % n)); out.append(ask(prog, n, c, ceiling=128 * MB if prog == ours else 0, become=False)[0] if prog == ours else ask(prog, n, c)[0])
    is_("in the cache: " + what, out[0] == out[1] or out[0][0] == 77 and not out[0][1], *out)
def sparse(f, tail=b""):
    with open(f, "wb") as x: x.truncate(3 << 30); x.seek(0, 2); x.write(tail)
lying("a link to /dev/zero", lambda f: os.symlink("/dev/zero", f)); lying("3 GB of nothing", sparse); lying("3 GB of nothing, then a zip", lambda f: sparse(f, other)); lying("a folder", os.mkdir); lying("an empty file", lambda f: open(f, "w").close()); lying("a link to a good file", lambda f: (open(d + "/good.zip", "wb").write(other), os.symlink(d + "/good.zip", f))); lying("a link to nowhere", lambda f: os.symlink(d + "/nowhere", f)); lying("a file that nobody may read", lambda f: (open(f, "wb").write(other), os.chmod(f, 0)))
for mask in (0, 0o002, 0o022, 0o077):
    modes = []
    for prog in (ours, gh): c = folder() + "/new/deep"; ask(prog, n, c, umask=mask); modes.append([oct(os.stat(p).st_mode & 0o777) for p in (c + "/gh", c, os.path.dirname(c))])
    is_("folders with umask %03o: %s" % (mask, modes[0][0]), modes[0] == modes[1], modes)

# Keeping a file on a disk that can't make files without a name.
src = d + "/keep.c"; open(src, "w").write('#include "%s/../static/checkout.c"\nint main(int c, char **v) { static char b[8 << 20]; memset(b, v[3][0], sizeof b); return !bh_keep(v[1], strlen(v[1]) + 1, v[2], strlen(v[2]) + 1, b, sizeof b); }\n' % HERE)
subprocess.run([cc, "-O1", "-DSECOND_WAY", "-o", d + "/keep", src], check=True); keep = lambda f, c="a", **k: subprocess.Popen([d + "/keep", f, "x.zip", c], **k); whole = lambda f: (lambda b: len(b) == 8 * MB and len(set(b)) == 1)(open(f + "/x.zip", "rb").read())
f = folder(); is_("second way: kept, for the owner alone, nothing beside it", keep(f).wait() == 0 and whole(f) and os.stat(f + "/x.zip").st_mode & 0o777 == 0o600 and os.listdir(f) == ["x.zip"], os.listdir(f)); half = left = 0
for i in range(60):
    f = folder(); p = keep(f); time.sleep(r.random() * .012); p.kill(); p.wait(); half += os.path.exists(f + "/x.zip") and not whole(f); left += os.path.exists(f + "/x.zip.part"); ok = keep(f).wait() == 0 and whole(f) and os.listdir(f) == ["x.zip"]
    if not ok: break
is_("second way: 60 kills, %d left a part, and the next call took it over" % left, ok and not half and left, half, left, os.listdir(f))
def small(): signal.signal(signal.SIGXFSZ, signal.SIG_IGN); resource.setrlimit(resource.RLIMIT_FSIZE, (MB, MB))
f = folder(); is_("second way: a write that fails leaves nothing", keep(f, preexec_fn=small, restore_signals=False).wait() == 1 and not os.listdir(f), os.listdir(f))
f = folder(); ps = [keep(f, chr(97 + i)) for i in range(12)]; codes = [p.wait() for p in ps]; is_("second way: 12 at once", not any(codes) and whole(f) and os.listdir(f) == ["x.zip"], codes, os.listdir(f))
f = folder(); open(f + "/victim", "w").write("mine"); os.symlink(f + "/victim", f + "/x.zip.part"); is_("second way: a link in the part's place isn't followed", keep(f).wait() == 1 and open(f + "/victim").read() == "mine"); os.unlink(f + "/x.zip.part"); os.link(f + "/victim", f + "/x.zip.part"); is_("second way: nor a second name of another file", keep(f).wait() == 1 and open(f + "/victim").read() == "mine")
subprocess.run(["chmod", "-R", "u+rwX", d]); shutil.rmtree(d, ignore_errors=True); print("%d wrong" % bad); sys.exit(bad > 0)
